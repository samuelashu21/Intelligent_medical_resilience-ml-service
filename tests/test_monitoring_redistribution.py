import pytest

from app.monitoring.evaluation.redistribution import (
    evaluate_redistribution,
)


def test_redistribution_evaluation():

    result = evaluate_redistribution(
        total_shortage=1000,
        allocated_quantity=700,
        donor_protected_stock_violations=0,
        recipient_count=10,
        served_recipient_count=7,
        total_distance_km=120,
        total_transport_cost=2500,
        expired_batches_transferred=0,
    )

    assert result["shortage_fulfillment_rate"] == 0.7
    assert result["recipient_coverage_rate"] == 0.7
    assert result["donor_protected_stock_violations"] == 0


def test_allocation_cannot_exceed_shortage():

    with pytest.raises(ValueError):
        evaluate_redistribution(
            total_shortage=100,
            allocated_quantity=200,
            donor_protected_stock_violations=0,
            recipient_count=2,
            served_recipient_count=2,
            total_distance_km=10,
            total_transport_cost=100,
            expired_batches_transferred=0,
        )