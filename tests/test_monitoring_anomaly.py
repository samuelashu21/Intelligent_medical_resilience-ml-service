import pytest

from app.monitoring.evaluation.anomaly import (
    evaluate_labeled_anomalies,
    evaluate_unlabeled_anomalies,
)


def test_labeled_anomaly_evaluation():

    result = evaluate_labeled_anomalies(
        y_true=[0, 1, 0, 1],
        anomaly_scores=[0.1, 0.9, 0.2, 0.8],
        predicted_labels=[0, 1, 0, 1],
    )

    assert result["precision"] == 1.0
    assert result["recall"] == 1.0


def test_unlabeled_anomaly_evaluation():

    result = evaluate_unlabeled_anomalies(
        anomaly_scores=[0.1, 0.8, -0.5, 0.2],
        predicted_labels=[0, 0, 1, 0],
        review_capacity=2,
    )

    assert result["sample_count"] == 4
    assert result["predicted_anomaly_count"] == 1
    assert result["top_k_count"] == 2


def test_empty_anomaly_data_rejected():

    with pytest.raises(ValueError):
        evaluate_unlabeled_anomalies(
            [],
            [],
        )