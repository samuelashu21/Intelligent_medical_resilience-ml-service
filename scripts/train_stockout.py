import json

import joblib
import pandas as pd

from app.stockout.artifacts import (
    save_stockout_registry,
)

from app.stockout.config import (
    PROCESSED_DATA_DIR,
    ARTIFACT_DIR,
    EXPERIMENT_DIR,
    FEATURE_COLUMNS,
    HORIZONS,
)

from app.stockout.dataset import (
    load_stockout_dataset,
)

from app.stockout.features import (
    engineer_stockout_features,
)

from app.stockout.labels import (
    create_future_stockout_labels,
)

from app.stockout.training import (
    chronological_stockout_split,
    train_stockout_model,
)

from app.stockout.metrics import (
    select_alert_threshold,
    evaluate_stockout_predictions,
)

from app.stockout.models import (
    create_random_forest,
    create_xgboost,
)


def main():

    input_path = (
        PROCESSED_DATA_DIR
        / "stockout_labeled.csv"
    )

    df = load_stockout_dataset(
        input_path
    )

    df = engineer_stockout_features(df)

    # The labels should already exist in stockout_labeled.csv.
    # If they do not, construct them from a properly ordered
    # daily snapshot dataset before running training.

    train_df, validation_df, test_df = (
        chronological_stockout_split(
            df,
            purge_days=30,
        )
    )

    print("Training records:", len(train_df))
    print("Validation records:", len(validation_df))
    print("Test records:", len(test_df))

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    EXPERIMENT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    factory = {
        "random_forest": create_random_forest,
        "xgboost": create_xgboost,
    }

    results = []
    registry = {}

    for horizon in HORIZONS:

        target = f"stockout_within_{horizon}d"

        best_model_name = None
        best_validation_pr_auc = -1
        best_threshold = 0.5

        for model_name in [
            "random_forest",
            "xgboost",
        ]:

            validation_result = train_stockout_model(
                model_name,
                train_df,
                validation_df,
                horizon,
            )

            model = validation_result["model"]

            probabilities = (
                validation_result[
                    "validation_probabilities"
                ]
            )

            y_validation = (
                validation_result[
                    "validation_actual"
                ]
            )

            threshold = select_alert_threshold(
                y_validation,
                probabilities,
                minimum_precision=0.50,
            )

            validation_metrics = (
                evaluate_stockout_predictions(
                    y_validation,
                    probabilities,
                    threshold,
                )
            )

            pr_auc = validation_metrics["pr_auc"]

            score = (
                pr_auc
                if pr_auc is not None
                else -1
            )

            results.append({
                "model": model_name,
                "horizon_days": horizon,
                "dataset": "validation",
                **validation_metrics,
            })

            if score > best_validation_pr_auc:

                best_validation_pr_auc = score
                best_model_name = model_name
                best_threshold = threshold

        if best_model_name is None:
            raise RuntimeError(
                f"No model selected for {horizon}-day prediction."
            )

        # Refit using train + validation data.
        development_df = pd.concat(
            [
                train_df,
                validation_df,
            ],
            ignore_index=True,
        )

        development = development_df.dropna(
            subset=[target]
        )

        y_development = development[
            target
        ].astype(int)

        if y_development.nunique() < 2:
            raise ValueError(
                f"Development data has one class for {horizon} days."
            )

        X_development = development[
            FEATURE_COLUMNS
        ].fillna(-1)

        if best_model_name == "random_forest":

            final_model = factory[
                best_model_name
            ]()

        else:

            from app.stockout.training import (
                calculate_class_weight_ratio,
            )

            final_model = create_xgboost(
                scale_pos_weight=calculate_class_weight_ratio(
                    y_development
                )
            )

        final_model.fit(
            X_development,
            y_development,
        )

        # The test dataset is used once for final evaluation.
        test = test_df.dropna(
            subset=[target]
        )

        if test.empty:
            raise ValueError(
                f"No test labels for {horizon}-day prediction."
            )

        probabilities = final_model.predict_proba(
            test[FEATURE_COLUMNS].fillna(-1)
        )[:, 1]

        test_metrics = evaluate_stockout_predictions(
            test[target].astype(int),
            probabilities,
            threshold=best_threshold,
        )

        results.append({
            "model": best_model_name,
            "horizon_days": horizon,
            "dataset": "test",
            **test_metrics,
        })

        artifact_path = (
            ARTIFACT_DIR
            / f"{best_model_name}_{horizon}d_v1.joblib"
        )

        joblib.dump(
            {
                "model": final_model,
                "model_name": best_model_name,
                "horizon_days": horizon,
                "threshold": best_threshold,
                "feature_columns": FEATURE_COLUMNS,
            },
            artifact_path,
        )

        registry[str(horizon)] = {
            "model_name": best_model_name,
            "artifact": artifact_path.name,
            "threshold": best_threshold,
            "horizon_days": horizon,
        }

        print(
            f"\nHorizon: {horizon} days"
        )

        print(
            "Selected model:",
            best_model_name,
        )

        print(
            "Validation threshold:",
            best_threshold,
        )

        print(
            "Test metrics:",
            json.dumps(
                test_metrics,
                indent=4,
            ),
        )

    comparison = pd.DataFrame(results)

    comparison.to_csv(
        EXPERIMENT_DIR / "model_comparison.csv",
        index=False,
    )

    save_stockout_registry(
        ARTIFACT_DIR / "registry.json",
        registry,
    )

    print("\nStockout model training completed.")

    print(
        comparison.to_string(
            index=False
        )
    )


if __name__ == "__main__":
    main()