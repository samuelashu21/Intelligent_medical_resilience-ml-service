import joblib
import pandas as pd

from app.anomaly.config import (
    ARTIFACT_DIR,
    ANOMALY_FEATURES,
)

from app.anomaly.features import (
    engineer_anomaly_features,
)

from app.anomaly.statistical import (
    detect_statistical_anomalies,
)

from app.anomaly.rules import (
    apply_anomaly_rules,
)

from app.anomaly.scoring import (
    score_anomalies,
    classify_anomaly_severity,
)

from app.anomaly.explainability import (
    explain_anomaly,
    classify_anomaly_category,
)


def load_anomaly_artifact(
    model_name="supply_chain",
):

    path = (
        ARTIFACT_DIR
        / f"{model_name}.joblib"
    )

    if not path.exists():

        raise FileNotFoundError(
            f"Anomaly model not found: {path}"
        )

    return joblib.load(path)


def detect_anomalies(
    df,
    model_name="supply_chain",
):

    artifact = load_anomaly_artifact(
        model_name
    )

    model = artifact["model"]

    features = artifact.get(
        "feature_columns",
        ANOMALY_FEATURES,
    )

    result = engineer_anomaly_features(
        df
    )

    result = detect_statistical_anomalies(
        result,
        columns=[
            "consumed_quantity",
            "adjustment_quantity",
            "received_quantity",
        ],
    )

    result = apply_anomaly_rules(
        result
    )

    result = score_anomalies(
        model=model,
        df=result,
        feature_columns=features,
        reference_scores=artifact.get(
            "reference_scores"
        ),
    )

    result["anomaly_category"] = result.apply(
        classify_anomaly_category,
        axis=1,
    )

    result["severity"] = result.apply(
        classify_anomaly_severity,
        axis=1,
    )

    result["explanations"] = result.apply(
        lambda row: explain_anomaly(
            row.to_dict()
        ),
        axis=1,
    )

    return result