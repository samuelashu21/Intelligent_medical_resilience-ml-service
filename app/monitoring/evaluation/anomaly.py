import numpy as np

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
)


def evaluate_labeled_anomalies(
    y_true,
    anomaly_scores,
    predicted_labels,
) -> dict:

    actual = np.asarray(y_true, dtype=int)
    scores = np.asarray(anomaly_scores, dtype=float)
    predicted = np.asarray(predicted_labels, dtype=int)

    if not (
        len(actual) == len(scores) == len(predicted)
    ):
        raise ValueError("Input lengths must match.")

    if len(actual) == 0:
        raise ValueError("Evaluation data is empty.")

    if not np.isin(actual, [0, 1]).all():
        raise ValueError("Labels must be binary.")

    if not np.isin(predicted, [0, 1]).all():
        raise ValueError("Predicted labels must be binary.")

    if not np.isfinite(scores).all():
        raise ValueError("Anomaly scores must be finite.")

    result = {
        "precision": float(
            precision_score(
                actual,
                predicted,
                zero_division=0,
            )
        ),
        "recall": float(
            recall_score(
                actual,
                predicted,
                zero_division=0,
            )
        ),
        "f1": float(
            f1_score(
                actual,
                predicted,
                zero_division=0,
            )
        ),
        "sample_count": int(len(actual)),
    }

    if len(np.unique(actual)) == 2:
        result["average_precision"] = float(
            average_precision_score(
                actual,
                scores,
            )
        )
    else:
        result["average_precision"] = float("nan")

    return result


def evaluate_unlabeled_anomalies(
    anomaly_scores,
    predicted_labels,
    review_capacity=50,
) -> dict:

    scores = np.asarray(
        anomaly_scores,
        dtype=float,
    )

    labels = np.asarray(
        predicted_labels,
        dtype=int,
    )

    if len(scores) != len(labels):
        raise ValueError("Input lengths must match.")

    if len(scores) == 0:
        raise ValueError("Evaluation data is empty.")

    if not np.isfinite(scores).all():
        raise ValueError("Anomaly scores must be finite.")

    if not np.isin(labels, [0, 1]).all():
        raise ValueError("Predicted labels must be binary.")

    if review_capacity < 1:
        raise ValueError("Review capacity must be positive.")

    review_count = min(
        review_capacity,
        len(scores),
    )

    # The existing Phase 35 scoring convention uses lower
    # decision_function scores as more anomalous.
    top_k_indices = np.argsort(scores)[:review_count]

    return {
        "sample_count": int(len(scores)),
        "anomaly_rate": float(labels.mean()),
        "predicted_anomaly_count": int(labels.sum()),
        "review_capacity": int(review_capacity),
        "top_k_count": int(review_count),
        "top_k_mean_score": float(
            scores[top_k_indices].mean()
        ),
        "evaluation_mode": "UNLABELED_OPERATIONAL_REVIEW",
    }