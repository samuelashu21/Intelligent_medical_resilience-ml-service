import math

from app.redistribution.schemas import RecipientDemand


def calculate_recipient_available_stock(
    recipient: RecipientDemand,
) -> int:

    return max(
        0,
        recipient.quantity_on_hand
        - recipient.quantity_reserved
        + recipient.incoming_confirmed_quantity,
    )


def calculate_recipient_target_stock(
    recipient: RecipientDemand,
) -> int:

    return math.ceil(
        recipient.daily_demand
        * recipient.target_coverage_days
    )


def calculate_recipient_shortage(
    recipient: RecipientDemand,
) -> int:

    target = calculate_recipient_target_stock(
        recipient
    )

    available = calculate_recipient_available_stock(
        recipient
    )

    return max(
        0,
        target - available,
    )


def calculate_recipient_days_of_stock(
    recipient: RecipientDemand,
) -> float:

    available = calculate_recipient_available_stock(
        recipient
    )

    if recipient.daily_demand <= 0:
        return float("inf") if available > 0 else 0.0

    return available / recipient.daily_demand