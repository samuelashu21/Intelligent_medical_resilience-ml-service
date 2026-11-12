import numpy as np

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
)


import numpy as np

from sklearn.metrics import (
    precision_score,
    recall_score,
)

def evaluate_stockout_predictions(
    y_true,
    probabilities,
    threshold=0.5,
):

    y_true = np.asarray(y_true, dtype=int)

    probabilities = np.asarray(
        probabilities,
        dtype=float,
    )

    predictions = (
        probabilities >= threshold
    ).astype(int)

    result = {
        "threshold": float(threshold),

        "accuracy": float(
            accuracy_score(
                y_true,
                predictions,
            )
        ),

        "precision": float(
            precision_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "recall": float(
            recall_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "f1": float(
            f1_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "confusion_matrix": (
            confusion_matrix(
                y_true,
                predictions,
                labels=[0, 1],
            ).tolist()
        ),

        "brier_score": float(
            brier_score_loss(
                y_true,
                probabilities,
            )
        ),
    }

    if len(np.unique(y_true)) == 2:

        result["roc_auc"] = float(
            roc_auc_score(
                y_true,
                probabilities,
            )
        )

        result["pr_auc"] = float(
            average_precision_score(
                y_true,
                probabilities,
            )
        )

    else:

        result["roc_auc"] = None
        result["pr_auc"] = None

    return result





def select_alert_threshold(
    y_true,
    probabilities,
    minimum_precision=0.50,
):

    y_true = np.asarray(
        y_true,
        dtype=int,
    )

    probabilities = np.asarray(
        probabilities,
        dtype=float,
    )

    candidates = np.arange(
        0.10,
        0.91,
        0.05,
    )

    valid = []

    for threshold in candidates:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_true,
            predictions,
            zero_division=0,
        )

        recall = recall_score(
            y_true,
            predictions,
            zero_division=0,
        )

        if precision >= minimum_precision:

            valid.append({
                "threshold": float(threshold),
                "precision": float(precision),
                "recall": float(recall),
            })

    if not valid:

        # Explicit fallback: choose the threshold with
        # the best F1 score if the precision constraint
        # cannot be achieved.
        from sklearn.metrics import f1_score

        fallback = []

        for threshold in candidates:

            predictions = (
                probabilities >= threshold
            ).astype(int)

            fallback.append((
                f1_score(
                    y_true,
                    predictions,
                    zero_division=0,
                ),
                float(threshold),
            ))

        return max(fallback)[1]

    best = sorted(
        valid,
        key=lambda item: (
            item["recall"],
            item["precision"],
        ),
        reverse=True,
    )[0]

    return best["threshold"]