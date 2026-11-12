from app.redistribution.schemas import RecipientDemand
from app.redistribution.shortage import (
    calculate_recipient_days_of_stock,
    calculate_recipient_shortage,
)


def calculate_recipient_priority(
    recipient: RecipientDemand,
) -> float:

    days_of_stock = calculate_recipient_days_of_stock(
        recipient
    )

    shortage = calculate_recipient_shortage(
        recipient
    )

    urgency = recipient.risk_score

    stockout_risk = (
        recipient.stockout_probability_7d * 100
    )

    criticality = recipient.criticality_score

    # Essential medicine receives a minimum clinical priority.
    if recipient.is_essential_medicine:
        criticality = max(criticality, 75)

    # Give additional urgency to recipients with very low coverage.
    if days_of_stock <= 7:
        coverage_urgency = 100
    elif days_of_stock <= 14:
        coverage_urgency = 85
    elif days_of_stock <= 30:
        coverage_urgency = 65
    elif days_of_stock <= 60:
        coverage_urgency = 35
    else:
        coverage_urgency = 10

    if shortage <= 0:
        return 0.0

    priority = (
        0.35 * urgency
        + 0.30 * stockout_risk
        + 0.20 * criticality
        + 0.15 * coverage_urgency
    )

    return round(priority, 2)