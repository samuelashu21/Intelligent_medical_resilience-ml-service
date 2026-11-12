def evaluate_redistribution(
    total_shortage,
    allocated_quantity,
    donor_protected_stock_violations,
    recipient_count,
    served_recipient_count,
    total_distance_km,
    total_transport_cost,
    expired_batches_transferred,
) -> dict:

    if total_shortage < 0:
        raise ValueError("Total shortage cannot be negative.")

    if allocated_quantity < 0:
        raise ValueError("Allocated quantity cannot be negative.")

    if allocated_quantity > total_shortage:
        raise ValueError(
            "Allocated quantity exceeds total shortage."
        )

    if recipient_count < 0 or served_recipient_count < 0:
        raise ValueError("Recipient counts cannot be negative.")

    if served_recipient_count > recipient_count:
        raise ValueError(
            "Served recipients cannot exceed total recipients."
        )

    if donor_protected_stock_violations < 0:
        raise ValueError("Violation count cannot be negative.")

    if expired_batches_transferred < 0:
        raise ValueError("Expired batch count cannot be negative.")

    if total_distance_km < 0 or total_transport_cost < 0:
        raise ValueError("Distance and cost cannot be negative.")

    fulfillment_rate = (
        allocated_quantity / total_shortage
        if total_shortage > 0
        else 0.0
    )

    recipient_coverage = (
        served_recipient_count / recipient_count
        if recipient_count > 0
        else 0.0
    )

    return {
        "shortage_fulfillment_rate": float(
            fulfillment_rate
        ),
        "recipient_coverage_rate": float(
            recipient_coverage
        ),
        "donor_protected_stock_violations": int(
            donor_protected_stock_violations
        ),
        "total_distance_km": float(total_distance_km),
        "total_transport_cost": float(total_transport_cost),
        "expired_batches_transferred": int(
            expired_batches_transferred
        ),
    }