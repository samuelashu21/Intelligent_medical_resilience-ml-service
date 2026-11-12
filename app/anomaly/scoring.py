import numpy as np
import pandas as pd


def score_anomalies(
    model,
    df,
    feature_columns,
    reference_scores=None,
):

    X = df[feature_columns]

    decision_scores = model.decision_function(
        X
    )

    predictions = model.predict(X)

    result = df.copy()

    result["is_ml_anomaly"] = (
        predictions == -1
    )

    result["decision_score"] = (
        decision_scores
    )

    if reference_scores is not None:

        reference_scores = np.asarray(
            reference_scores,
            dtype=float,
        )

        # Smaller decision scores indicate greater anomaly.
        # Percentile gives a comparable severity ranking.
        result["anomaly_severity_score"] = (
            100.0
            * (
                1.0
                - np.searchsorted(
                    np.sort(reference_scores),
                    decision_scores,
                    side="right",
                ) / len(reference_scores)
            )
        )

    else:

        result["anomaly_severity_score"] = np.nan

    return result



def classify_anomaly_severity(row):

    from app.anomaly.config import RULE_SEVERITY

    priorities = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
        "CRITICAL": 4,
    }

    triggered = []

    for rule, severity in RULE_SEVERITY.items():

        if bool(row.get(rule, False)):

            triggered.append(severity)

    if row.get("is_ml_anomaly", False):

        triggered.append("MEDIUM")

    if not triggered:

        return "NORMAL"

    return max(
        triggered,
        key=lambda value: priorities[value],
    )