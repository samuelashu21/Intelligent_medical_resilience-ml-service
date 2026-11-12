from collections import defaultdict

from app.redistribution.schemas import RedistributionRequest


def validate_redistribution_request(
    request: RedistributionRequest,
) -> None:

    donor_keys = set()
    recipient_keys = set()
    route_keys = set()

    for donor in request.donors:
        key = (donor.facility_id, donor.medicine_id)

        if key in donor_keys:
            raise ValueError(
                f"Duplicate donor record: {key}"
            )

        donor_keys.add(key)

        if not donor.facility_id.strip():
            raise ValueError("Donor facility ID is required.")

        if not donor.medicine_id.strip():
            raise ValueError("Donor medicine ID is required.")

        batch_ids = set()

        for batch in donor.batches:
            if batch.batch_id in batch_ids:
                raise ValueError(
                    f"Duplicate batch ID in donor {donor.facility_id}."
                )

            batch_ids.add(batch.batch_id)

            if batch.quantity_reserved > batch.quantity_on_hand:
                raise ValueError(
                    f"Reserved quantity exceeds batch stock: {batch.batch_id}"
                )

    for recipient in request.recipients:
        key = (recipient.facility_id, recipient.medicine_id)

        if key in recipient_keys:
            raise ValueError(
                f"Duplicate recipient record: {key}"
            )

        recipient_keys.add(key)

    for route in request.routes:
        key = (
            route.donor_facility_id,
            route.recipient_facility_id,
        )

        if key in route_keys:
            raise ValueError(
                f"Duplicate route: {key}"
            )

        route_keys.add(key)

        if route.donor_facility_id == route.recipient_facility_id:
            raise ValueError(
                "Donor and recipient facilities must be different."
            )

    # A facility cannot simultaneously be represented as both
    # donor and recipient for the same medicine in this request.
    # This avoids circular allocation in one optimization run.
    donor_recipient_overlap = donor_keys.intersection(recipient_keys)

    if donor_recipient_overlap:
        raise ValueError(
            "A facility–medicine combination cannot be both donor "
            "and recipient in the same optimization request."
        )

    # Ensure the request includes only relevant route candidates.
    donor_facility_ids = {key[0] for key in donor_keys}
    recipient_facility_ids = {key[0] for key in recipient_keys}

    for route in request.routes:
        if route.donor_facility_id not in donor_facility_ids:
            raise ValueError(
                "Route references an unknown donor facility."
            )

        if route.recipient_facility_id not in recipient_facility_ids:
            raise ValueError(
                "Route references an unknown recipient facility."
            )