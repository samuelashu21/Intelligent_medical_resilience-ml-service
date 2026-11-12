import numpy as np

from sklearn.metrics import (
    ndcg_score,
    average_precision_score,
)


def evaluate_risk_ranking(
    y_true,
    risk_scores,
    k=10,
) -> dict:

    actual = np.asarray(y_true, dtype=int)
    scores = np.asarray(risk_scores, dtype=float)

    if len(actual) != len(scores):
        raise ValueError("Input lengths must match.")

    if len(actual) == 0:
        raise ValueError("Evaluation dataset is empty.")

    if not np.isin(actual, [0, 1]).all():
        raise ValueError("Actual outcomes must be binary.")

    if not np.isfinite(scores).all():
        raise ValueError("Risk scores must be finite.")

    if (scores < 0).any() or (scores > 100).any():
        raise ValueError("Risk scores must be between 0 and 100.")

    if k < 1:
        raise ValueError("K must be positive.")

    k = min(k, len(actual))

    ranked_indices = np.argsort(
        scores
    )[::-1][:k]

    top_k_labels = actual[ranked_indices]

    precision_at_k = (
        float(top_k_labels.sum() / k)
    )

    total_positives = actual.sum()

    recall_at_k = (
        float(top_k_labels.sum() / total_positives)
        if total_positives > 0
        else float("nan")
    )

    if len(np.unique(actual)) == 2:
        average_precision = float(
            average_precision_score(
                actual,
                scores,
            )
        )
    else:
        average_precision = float("nan")

    ndcg = float(
        ndcg_score(
            actual.reshape(1, -1),
            scores.reshape(1, -1),
            k=k,
        )
    )

    return {
        "precision_at_k": precision_at_k,
        "recall_at_k": recall_at_k,
        "ndcg_at_k": ndcg,
        "average_precision": average_precision,
        "k": int(k),
        "positive_count": int(total_positives),
        "sample_count": int(len(actual)),
    }


def evaluate_early_warning(
    detection_dates,
    stockout_dates,
) -> dict:

    if len(detection_dates) != len(stockout_dates):
        raise ValueError("Date arrays must have matching lengths.")

    lead_times = []

    for detection, stockout in zip(
        detection_dates,
        stockout_dates,
    ):

        if detection is None or stockout is None:
            continue

        days = (
            stockout - detection
        ).days

        if days >= 0:
            lead_times.append(days)

    if not lead_times:
        return {
            "valid_cases": 0,
            "mean_lead_time_days": float("nan"),
            "median_lead_time_days": float("nan"),
        }

    return {
        "valid_cases": len(lead_times),
        "mean_lead_time_days": float(
            np.mean(lead_times)
        ),
        "median_lead_time_days": float(
            np.median(lead_times)
        ),
    }