import pytest

from app.monitoring.evaluation.risk import (
    evaluate_risk_ranking,
)


def test_risk_ranking():

    result = evaluate_risk_ranking(
        y_true=[1, 0, 1, 0, 1],
        risk_scores=[95, 30, 90, 20, 80],
        k=3,
    )

    assert result["precision_at_k"] == 1.0
    assert result["recall_at_k"] == 1.0
    assert result["ndcg_at_k"] > 0


def test_risk_ranking_rejects_invalid_scores():

    with pytest.raises(ValueError):
        evaluate_risk_ranking(
            [1, 0],
            [120, 30],
        )


def test_risk_ranking_with_no_positive_outcomes():

    result = evaluate_risk_ranking(
        [0, 0, 0],
        [90, 70, 20],
        k=2,
    )

    assert result["precision_at_k"] == 0
    assert result["recall_at_k"] != result["recall_at_k"]