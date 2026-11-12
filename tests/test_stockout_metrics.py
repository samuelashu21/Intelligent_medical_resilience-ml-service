from app.stockout.metrics import (
    evaluate_stockout_predictions,
    select_alert_threshold,
)


def test_stockout_metrics():

    y_true = [0, 0, 1, 1]

    probabilities = [
        0.1,
        0.2,
        0.8,
        0.9,
    ]

    result = evaluate_stockout_predictions(
        y_true,
        probabilities,
        threshold=0.5,
    )

    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1"] == 1.0
    assert result["pr_auc"] == 1.0


def test_alert_threshold_is_valid():

    y_true = [0, 0, 1, 1]

    probabilities = [
        0.1,
        0.2,
        0.8,
        0.9,
    ]

    threshold = select_alert_threshold(
        y_true,
        probabilities,
        minimum_precision=0.5,
    )

    assert 0.1 <= threshold <= 0.9