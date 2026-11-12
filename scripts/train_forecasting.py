import json

import pandas as pd

from app.forecasting.config import (
    PROCESSED_DATA_DIR,
    ARTIFACT_DIR,
    EXPERIMENT_DIR,
    FEATURE_COLUMNS,
    TARGET_COLUMN,
)

from app.forecasting.dataset import (
    load_forecasting_dataset,
)

from app.forecasting.evaluation import (
    compare_models,
    evaluate_test_set,
)

from app.forecasting.training import (
    train_model,
    save_model,
)

from app.forecasting.artifacts import (
    save_experiment,
)

from app.forecasting.models import (
    create_random_forest,
    create_xgboost,
)

from app.forecasting.metrics import (
    evaluate_forecast,
)


def main():

    train_path = (
        PROCESSED_DATA_DIR
        / "demand_train.csv"
    )

    validation_path = (
        PROCESSED_DATA_DIR
        / "demand_validation.csv"
    )

    test_path = (
        PROCESSED_DATA_DIR
        / "demand_test.csv"
    )

    train_df = load_forecasting_dataset(
        train_path
    )

    validation_df = load_forecasting_dataset(
        validation_path
    )

    test_df = load_forecasting_dataset(
        test_path
    )

    print("Training rows:", len(train_df))
    print("Validation rows:", len(validation_df))
    print("Test rows:", len(test_df))

    print("\nComparing forecasting models...")

    comparison, _ = compare_models(
        train_df,
        validation_df,
    )

    print("\nValidation results:")
    print(comparison.to_string(index=False))

    # Select the best machine-learning model using
    # validation performance, not test performance.
    ml_results = comparison[
        comparison["model"].isin([
            "random_forest",
            "xgboost",
        ])
    ]

    if ml_results.empty:
        raise RuntimeError(
            "No machine-learning model was evaluated."
        )

    best_model_name = (
        ml_results.iloc[0]["model"]
    )

    print(
        "\nSelected machine-learning model:",
        best_model_name,
    )

    # Refit using training + validation data.
    model_factory = {
        "random_forest": create_random_forest,
        "xgboost": create_xgboost,
    }

    development_df = pd.concat(
        [
            train_df,
            validation_df,
        ],
        ignore_index=True,
    ).sort_values(
        "period"
    )

    final_model = model_factory[
        best_model_name
    ]()

    final_model.fit(
        development_df[FEATURE_COLUMNS].fillna(0),
        development_df[TARGET_COLUMN],
    )

    test_predictions = final_model.predict(
        test_df[FEATURE_COLUMNS].fillna(0)
    ).clip(min=0)

    test_metrics = evaluate_forecast(
        test_df[TARGET_COLUMN],
        test_predictions,
    )

    artifact_path = save_model(
        final_model,
        best_model_name,
        version="v1",
    )

    save_experiment(
        model_name=best_model_name,
        metrics=test_metrics,
        artifact_path=artifact_path,
        dataset_name="phase31_monthly_features",
        parameters={
            "feature_columns": FEATURE_COLUMNS,
            "target_column": TARGET_COLUMN,
            "selection_metric": "validation_mae",
        },
    )

    # Ensure the experiment directory exists before writing files
    EXPERIMENT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    comparison.to_csv(
        EXPERIMENT_DIR / "validation_comparison.csv",
        index=False,
    )

    pd.DataFrame({
        "actual": test_df[TARGET_COLUMN].values,
        "predicted": test_predictions,
    }).to_csv(
        EXPERIMENT_DIR / "test_predictions.csv",
        index=False,
    )

    with open(
        EXPERIMENT_DIR / "final_test_metrics.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            test_metrics,
            file,
            indent=4,
        )

    print("\nFinal test metrics:")
    print(
        json.dumps(
            test_metrics,
            indent=4,
        )
    )

    print("\nSaved model:", artifact_path)


if __name__ == "__main__":
    main()