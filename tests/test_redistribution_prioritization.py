from app.redistribution.schemas import RecipientDemand

from app.redistribution.prioritization import (
    calculate_recipient_priority,
)


def make_recipient(**overrides):

    values = {
        "facility_id": "FAC002",
        "medicine_id": "MED001",
        "organization_id": "ORG001",

        "quantity_on_hand": 20,
        "quantity_reserved": 0,
        "incoming_confirmed_quantity": 0,

        "daily_demand": 5,
        "target_coverage_days": 60,

        "risk_score": 90,
        "stockout_probability_7d": 0.90,
        "criticality_score": 95,

        "is_essential_medicine": True,
    }

    values.update(overrides)

    return RecipientDemand(**values)


def test_high_risk_recipient_has_positive_priority():

    recipient = make_recipient()

    priority = calculate_recipient_priority(recipient)

    assert priority > 0
    assert priority <= 100


def test_no_shortage_has_zero_priority():

    recipient = make_recipient(
        quantity_on_hand=1000,
    )

    priority = calculate_recipient_priority(recipient)

    assert priority == 0


def test_critical_recipient_has_higher_priority():

    critical = make_recipient(
        quantity_on_hand=10,
        risk_score=95,
        stockout_probability_7d=0.95,
        criticality_score=100,
    )

    low_risk = make_recipient(
        quantity_on_hand=200,
        risk_score=40,
        stockout_probability_7d=0.10,
        criticality_score=50,
        is_essential_medicine=False,
    )

    assert (
        calculate_recipient_priority(critical)
        > calculate_recipient_priority(low_risk)
    )