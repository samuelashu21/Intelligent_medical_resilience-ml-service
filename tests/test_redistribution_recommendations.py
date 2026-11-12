from app.redistribution.schemas import (
    DonorBatch,
    DonorStock,
    RecipientDemand,
    RouteInformation,
    RedistributionRequest,
)

from app.redistribution.recommendations import (
    build_recommendations,
)


def test_recommendation_contains_explanation():

    request = RedistributionRequest(
        donors=[
            DonorStock(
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
        ],

        recipients=[
            RecipientDemand(
                facility_id="FAC002",
                medicine_id="MED001",
                organization_id="ORG001",
                quantity_on_hand=20,
                quantity_reserved=0,
                daily_demand=10,
                target_coverage_days=60,
                risk_score=95,
                stockout_probability_7d=0.95,
                criticality_score=95,
                is_essential_medicine=True,
            )
        ],

        routes=[
            RouteInformation(
                donor_facility_id="FAC001",
                recipient_facility_id="FAC002",
                distance_km=10,
                estimated_transit_days=2,
                transport_cost=100,
                vehicle_capacity=300,
            )
        ],
    )

    response = build_recommendations(request)

    assert response.total_recommendations > 0

    recommendation = response.recommendations[0]

    assert recommendation.batch_id == "BATCH001"
    assert recommendation.recommended_quantity > 0
    assert len(recommendation.explanation) > 0
    assert len(recommendation.operational_actions) > 0
    assert recommendation.recommendation_status == "PROPOSED"