import pytest

from app.redistribution.schemas import (
    DonorBatch,
    DonorStock,
    RecipientDemand,
    RouteInformation,
    RedistributionRequest,
)

from app.redistribution.validation import (
    validate_redistribution_request,
)


def make_request():

    donor = DonorStock(
        facility_id="FAC001",
        medicine_id="MED001",
        organization_id="ORG001",
        daily_demand=5,
        minimum_stock=50,
        safety_stock=50,
        batches=[
            DonorBatch(
                batch_id="BATCH001",
                quantity_on_hand=500,
                quantity_reserved=20,
                expiry_days=300,
            )
        ],
    )

    recipient = RecipientDemand(
        facility_id="FAC002",
        medicine_id="MED001",
        organization_id="ORG001",
        quantity_on_hand=20,
        daily_demand=5,
        target_coverage_days=60,
        risk_score=90,
        stockout_probability_7d=0.90,
        criticality_score=95,
        is_essential_medicine=True,
    )

    route = RouteInformation(
        donor_facility_id="FAC001",
        recipient_facility_id="FAC002",
        distance_km=10,
        estimated_transit_days=2,
        vehicle_capacity=300,
    )

    return RedistributionRequest(
        donors=[donor],
        recipients=[recipient],
        routes=[route],
    )


def test_valid_request_passes():
    request = make_request()

    validate_redistribution_request(request)


def test_same_facility_cannot_be_donor_and_recipient():
    request = make_request()

    request.recipients[0].facility_id = "FAC001"

    with pytest.raises(ValueError):
        validate_redistribution_request(request)