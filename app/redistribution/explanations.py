from app.redistribution.schemas import (
    DonorStock,
    RecipientDemand,
    RouteInformation,
)


def explain_allocation(
    donor: DonorStock,
    recipient: RecipientDemand,
    route: RouteInformation,
    batch: dict,
    quantity: int,
) -> list[str]:

    explanations = []

    explanations.append(
        f"Recipient risk score is {recipient.risk_score:.1f}/100."
    )

    explanations.append(
        f"Predicted 7-day stockout probability is "
        f"{recipient.stockout_probability_7d:.1%}."
    )

    explanations.append(
        f"Recipient requires additional stock to reach its "
        f"{recipient.target_coverage_days}-day coverage target."
    )

    if recipient.is_essential_medicine:
        explanations.append(
            "The medicine is classified as essential."
        )

    if recipient.criticality_score >= 80:
        explanations.append(
            "The medicine has high clinical criticality."
        )

    if donor.daily_demand > 0:
        explanations.append(
            "Donor transfer quantity was limited by its "
            "protected inventory requirement."
        )

    explanations.append(
        f"Selected batch {batch['batch_id']} passed the "
        f"minimum remaining shelf-life check."
    )

    explanations.append(
        f"Estimated route distance is {route.distance_km:.1f} km."
    )

    explanations.append(
        f"Proposed quantity is {quantity} transferable units."
    )

    return explanations


def generate_operational_actions(
    donor: DonorStock,
    recipient: RecipientDemand,
    route: RouteInformation,
) -> list[str]:

    actions = [
        "Confirm the donor's physical stock and batch details.",
        "Obtain the required authorization before dispatch.",
        "Confirm transport availability and delivery arrangements.",
        "Record the transfer using the established transfer workflow.",
        "Reconcile the recipient's physical receipt before updating stock.",
    ]

    if recipient.anomaly_detected:
        actions.append(
            "Have an authorized pharmacist review the recipient's "
            "anomaly record before acting on the recommendation."
        )

    if route.estimated_transit_days > 7:
        actions.append(
            "Verify that the batch will retain sufficient shelf life "
            "through transportation and receipt."
        )

    return actions