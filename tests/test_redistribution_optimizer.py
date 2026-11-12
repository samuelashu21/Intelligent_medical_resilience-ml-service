from app.redistribution.schemas import (
    DonorBatch,
    DonorStock,
    RecipientDemand,
    RouteInformation,
    RedistributionRequest,
)

from app.redistribution.optimizer import (
    optimize_redistribution,
)


def make_request():

    donor = DonorStock(
        facility_id="FAC001",
        medicine_id="MED001",
        organization_id="ORG001",

        daily_demand=5,

        minimum_stock=100,
        safety_stock=150,

        batches=[
            DonorBatch(
                batch_id="BATCH001",
                quantity_on_hand=800,
                quantity_reserved=50,
                expiry_days=300,
            )
        ],
    )

    recipient = RecipientDemand(
        facility_id="FAC002",
        medicine_id="MED001",
        organization_id="ORG001",

        quantity_on_hand=20,
        quantity_reserved=0,
        incoming_confirmed_quantity=0,

        daily_demand=10,
        target_coverage_days=60,

        risk_score=95,
        stockout_probability_7d=0.95,
        criticality_score=95,

        is_essential_medicine=True,
    )

    route = RouteInformation(
        donor_facility_id="FAC001",
        recipient_facility_id="FAC002",

        distance_km=10,
        estimated_transit_days=2,

        transport_cost=100,
        route_available=True,
        vehicle_capacity=300,
    )

    return RedistributionRequest(
        donors=[donor],
        recipients=[recipient],
        routes=[route],
        minimum_remaining_shelf_life_days=90,
    )


def test_optimizer_produces_allocation():

    result = optimize_redistribution(make_request())

    assert result["solver_status"] in {
        "OPTIMAL",
        "FEASIBLE",
    }

    assert len(result["allocations"]) > 0


def test_optimizer_respects_vehicle_capacity():

    request = make_request()

    request.routes[0].vehicle_capacity = 50

    result = optimize_redistribution(request)

    total_allocated = sum(
        item["quantity"]
        for item in result["allocations"]
    )

    assert total_allocated <= 50


def test_optimizer_respects_donor_protection():

    request = make_request()

    result = optimize_redistribution(request)

    total_allocated = sum(
        item["quantity"]
        for item in result["allocations"]
    )

    # Eligible batch = 800 - 50 reserved = 750.
    # Donor protection = 150.
    # Transferable maximum = 600.
    assert total_allocated <= 600


def test_optimizer_does_not_exceed_recipient_shortage():

    request = make_request()

    result = optimize_redistribution(request)

    # Recipient target = 10 * 60 = 600.
    # Available = 20.
    # Shortage = 580.
    total_allocated = sum(
        item["quantity"]
        for item in result["allocations"]
    )

    assert total_allocated <= 580