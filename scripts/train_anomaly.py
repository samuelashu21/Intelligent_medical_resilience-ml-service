import json

from app.anomaly.config import (
    RAW_DATA_DIR,
    EXPERIMENT_DIR,
    ANOMALY_FEATURES,
    CONTAMINATION,
)

from app.anomaly.dataset import (
    load_anomaly_dataset,
    validate_anomaly_dataset,
)

from app.anomaly.features import (
    engineer_anomaly_features,
)

from app.anomaly.training import (
    chronological_split,
    train_anomaly_model,
)

from app.anomaly.rules import (
    apply_anomaly_rules,
)

from app.anomaly.scoring import (
    score_anomalies,
)

from app.anomaly.statistical import (
    detect_statistical_anomalies,
)

from app.anomaly.config import ARTIFACT_DIR

import joblib


def main():

    input_path = (
        RAW_DATA_DIR
        / "anomaly_observations.csv"
    )

    df = load_anomaly_dataset(
        input_path
    )

    validate_anomaly_dataset(
        df
    )

    df = engineer_anomaly_features(
        df
    )

    df = detect_statistical_anomalies(
        df,
        columns=[
            "consumed_quantity",
            "adjustment_quantity",
            "received_quantity",
        ],
    )

    df = apply_anomaly_rules(
        df
    )

    train_df, test_df = chronological_split(
        df
    )

    # Train using only historical observations.
    model = train_anomaly_model(
        train_df,
        ANOMALY_FEATURES,
        contamination=CONTAMINATION,
    )

    reference_scores = model.decision_function(
        train_df[ANOMALY_FEATURES]
    )

    # Score held-out future observations.
    scored_test = score_anomalies(
        model,
        test_df,
        ANOMALY_FEATURES,
        reference_scores=reference_scores,
    )

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    artifact_path = (
        ARTIFACT_DIR
        / "supply_chain.joblib"
    )

    joblib.dump(
        {
            "model": model,
            "model_name": "isolation_forest",
            "feature_columns": ANOMALY_FEATURES,
            "reference_scores": reference_scores,
            "contamination": CONTAMINATION,
        },
        artifact_path,
    )

    EXPERIMENT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    scored_test.to_csv(
        EXPERIMENT_DIR
        / "anomaly_test_results.csv",
        index=False,
    )

    summary = {
        "training_rows": len(train_df),
        "test_rows": len(test_df),
        "predicted_test_anomalies": int(
            scored_test["is_ml_anomaly"].sum()
        ),
        "predicted_test_anomaly_rate": float(
            scored_test["is_ml_anomaly"].mean()
        ),
        "contamination": CONTAMINATION,
        "model": "IsolationForest",
        "artifact": str(artifact_path),
    }

    with open(
        EXPERIMENT_DIR / "training_summary.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
        )

    print(
        json.dumps(
            summary,
            indent=4,
        )
    )


if __name__ == "__main__":
    main()