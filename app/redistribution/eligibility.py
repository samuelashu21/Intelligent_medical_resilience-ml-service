from app.redistribution.schemas import (
    DonorStock,
    RouteInformation,
)


def get_eligible_batches(
    donor: DonorStock,
    route: RouteInformation,
    minimum_remaining_shelf_life_days: int,
) -> list[dict]:

    eligible = []

    for batch in donor.batches:

        if not batch.approved:
            continue

        if batch.quarantined or batch.recalled:
            continue

        available = (
            batch.quantity_on_hand
            - batch.quantity_reserved
        )

        if available <= 0:
            continue

        transit_days = max(
            route.estimated_transit_days,
            batch.transit_days,
        )

        remaining_shelf_life = (
            batch.expiry_days - transit_days
        )

        if (
            remaining_shelf_life
            < minimum_remaining_shelf_life_days
        ):
            continue

        eligible.append({
            "batch_id": batch.batch_id,
            "available_quantity": available,
            "expiry_days": batch.expiry_days,
            "remaining_shelf_life_days": remaining_shelf_life,
        })

    # FEFO: earliest expiry first.
    eligible.sort(
        key=lambda item: (
            item["expiry_days"],
            item["batch_id"],
        )
    )

    return eligible


def calculate_donor_protected_stock(
    donor: DonorStock,
    buffer_days: int = 30,
) -> int:

    demand_buffer = round(
        donor.daily_demand * buffer_days
    )

    return max(
        donor.minimum_stock,
        donor.safety_stock,
        demand_buffer,
    )


def calculate_donor_transferable_quantity(
    donor: DonorStock,
    eligible_batches: list[dict],
    buffer_days: int = 30,
) -> int:

    eligible_total = sum(
        batch["available_quantity"]
        for batch in eligible_batches
    )

    protected_stock = calculate_donor_protected_stock(
        donor,
        buffer_days,
    )

    return max(
        0,
        eligible_total - protected_stock,
    )