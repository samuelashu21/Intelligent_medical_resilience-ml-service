import pytest

from app.monitoring.evaluation.stockout import (
    evaluate_stockout_predictions,
)


def test_stockout_metrics():

    result = evaluate_stockout_predictions(
        [1, 0, 1, 0, 1],
        [0.90, 0.10, 0.80, 0.20, 0.70],
        threshold=0.5,
    )

    assert result["recall"] == 1.0
    assert result["precision"] == 1.0
    assert result["f1"] == 1.0
    assert result["sample_count"] == 5


def test_single_class_labels():

    result = evaluate_stockout_predictions(
        [0, 0, 0],
        [0.1, 0.2, 0.3],
    )

    assert result["roc_auc"] != result["roc_auc"]
    assert result["pr_auc"] != result["pr_auc"]


def test_invalid_probability():

    with pytest.raises(ValueError):
        evaluate_stockout_predictions(
            [0, 1],
            [0.2, 1.5],
        )