import pytest

from app.stockout.risk import (
    classify_stockout_risk,
    recommend_stockout_action,
)


@pytest.mark.parametrize(
    "probability,expected",
    [
        (0.90, "CRITICAL"),
        (0.70, "HIGH"),
        (0.40, "MEDIUM"),
        (0.10, "LOW"),
    ],
)
def test_risk_classification(
    probability,
    expected,
):

    assert classify_stockout_risk(
        probability
    ) == expected


def test_urgent_replenishment():

    result = recommend_stockout_action(
        risk_level="HIGH",
        available_stock=20,
        daily_demand=10,
        incoming_quantity=0,
    )

    assert result[
        "recommended_action"
    ] == "URGENT_REPLENISHMENT"


def test_zero_daily_demand():

    result = recommend_stockout_action(
        risk_level="LOW",
        available_stock=100,
        daily_demand=0,
    )

    assert result["coverage_days"] is None