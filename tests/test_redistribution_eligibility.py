from app.redistribution.schemas import (
    DonorBatch,
    DonorStock,
    RouteInformation,
)

from app.redistribution.eligibility import (
    get_eligible_batches,
    calculate_donor_transferable_quantity,
)


def test_quarantined_batch_is_excluded():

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
                quantity_reserved=0,
                expiry_days=300,
                quarantined=True,
            )
        ],
    )

    route = RouteInformation(
        donor_facility_id="FAC001",
        recipient_facility_id="FAC002",
        distance_km=10,
    )

    eligible = get_eligible_batches(
        donor,
        route,
        90,
    )

    assert eligible == []


def test_expiring_batch_is_excluded():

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
                expiry_days=60,
            )
        ],
    )

    route = RouteInformation(
        donor_facility_id="FAC001",
        recipient_facility_id="FAC002",
        distance_km=10,
        estimated_transit_days=5,
    )

    eligible = get_eligible_batches(
        donor,
        route,
        90,
    )

    assert eligible == []


def test_fefo_orders_earliest_expiry_first():

    donor = DonorStock(
        facility_id="FAC001",
        medicine_id="MED001",
        organization_id="ORG001",
        daily_demand=5,
        minimum_stock=50,
        safety_stock=50,
        batches=[
            DonorBatch(
                batch_id="BATCH002",
                quantity_on_hand=200,
                expiry_days=250,
            ),
            DonorBatch(
                batch_id="BATCH001",
                quantity_on_hand=200,
                expiry_days=120,
            ),
        ],
    )

    route = RouteInformation(
        donor_facility_id="FAC001",
        recipient_facility_id="FAC002",
        distance_km=10,
        estimated_transit_days=2,
    )

    eligible = get_eligible_batches(
        donor,
        route,
        90,
    )

    assert eligible[0]["batch_id"] == "BATCH001"


def test_donor_transferable_quantity_preserves_stock():

    donor = DonorStock(
        facility_id="FAC001",
        medicine_id="MED001",
        organization_id="ORG001",
        daily_demand=5,
        minimum_stock=100,
        safety_stock=150,
        batches=[],
    )

    eligible_batches = [
        {
            "batch_id": "BATCH001",
            "available_quantity": 500,
            "expiry_days": 300,
            "remaining_shelf_life_days": 298,
        }
    ]

    transferable = calculate_donor_transferable_quantity(
        donor,
        eligible_batches,
        buffer_days=30,
    )

    # Demand buffer = 5 * 30 = 150.
    # Safety stock = 150.
    # Transferable = 500 - 150 = 350.
    assert transferable == 350