import numpy as np

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score,
    brier_score_loss,
    confusion_matrix,
)


def evaluate_stockout_predictions(
    y_true,
    probabilities,
    threshold=0.5,
) -> dict:

    actual = np.asarray(y_true, dtype=int)
    probabilities = np.asarray(
        probabilities,
        dtype=float,
    )

    if len(actual) != len(probabilities):
        raise ValueError("Input lengths must match.")

    if len(actual) == 0:
        raise ValueError("Evaluation dataset is empty.")

    if not np.isin(actual, [0, 1]).all():
        raise ValueError("Stockout labels must be binary.")

    if not np.isfinite(probabilities).all():
        raise ValueError("Probabilities contain non-finite values.")

    if ((probabilities < 0) | (probabilities > 1)).any():
        raise ValueError("Probabilities must be between 0 and 1.")

    if not 0 < threshold < 1:
        raise ValueError("Threshold must be between 0 and 1.")

    predicted = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1],
    ).ravel()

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

        "brier_score": float(
            brier_score_loss(
                actual,
                probabilities,
            )
        ),

        "true_positive": int(tp),
        "false_positive": int(fp),
        "true_negative": int(tn),
        "false_negative": int(fn),

        "sample_count": int(len(actual)),
        "positive_count": int(actual.sum()),
    }

    if len(np.unique(actual)) == 2:
        result["pr_auc"] = float(
            average_precision_score(
                actual,
                probabilities,
            )
        )

        result["roc_auc"] = float(
            roc_auc_score(
                actual,
                probabilities,
            )
        )
    else:
        result["pr_auc"] = float("nan")
        result["roc_auc"] = float("nan")

    return result


def evaluate_stockout_horizons(
    horizon_results: dict,
) -> dict:

    results = {}

    for horizon, values in horizon_results.items():

        results[str(horizon)] = (
            evaluate_stockout_predictions(
                values["actual"],
                values["probabilities"],
                values.get("threshold", 0.5),
            )
        )

    return results