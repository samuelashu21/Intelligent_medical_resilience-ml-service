from app.redistribution.schemas import RecipientDemand

from app.redistribution.shortage import (
    calculate_recipient_shortage,
    calculate_recipient_days_of_stock,
)


def make_recipient(**overrides):

    values = {
        "facility_id": "FAC002",
        "medicine_id": "MED001",
        "organization_id": "ORG001",

        "quantity_on_hand": 100,
        "quantity_reserved": 10,
        "incoming_confirmed_quantity": 20,

        "daily_demand": 5,
        "target_coverage_days": 60,

        "risk_score": 80,
        "stockout_probability_7d": 0.80,
        "criticality_score": 90,

        "is_essential_medicine": True,
    }

    values.update(overrides)

    return RecipientDemand(**values)


def test_recipient_shortage():

    recipient = make_recipient()

    # Target = 5 * 60 = 300.
    # Available = 100 - 10 + 20 = 110.
    assert calculate_recipient_shortage(recipient) == 190


def test_no_shortage_when_stock_exceeds_target():

    recipient = make_recipient(
        quantity_on_hand=500,
        quantity_reserved=0,
        incoming_confirmed_quantity=0,
    )

    assert calculate_recipient_shortage(recipient) == 0


def test_days_of_stock():

    recipient = make_recipient()

    # Available = 110, daily demand = 5.
    assert calculate_recipient_days_of_stock(recipient) == 22