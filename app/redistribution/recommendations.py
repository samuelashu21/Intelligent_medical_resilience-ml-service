from app.redistribution.schemas import (
    RedistributionRecommendation,
    RedistributionResponse,
)

from app.redistribution.optimizer import optimize_redistribution

from app.redistribution.explanations import (
    explain_allocation,
    generate_operational_actions,
)


def build_recommendations(request) -> RedistributionResponse:

    optimization = optimize_redistribution(request)

    successful = optimization["solver_status"] in {
        "OPTIMAL",
        "FEASIBLE",
    }

    if not successful:
        return RedistributionResponse(
            status="NO_FEASIBLE_PLAN",
            total_recommendations=0,
            total_quantity_recommended=0,
            critical_recommendations=0,
            high_recommendations=0,
            solver_status=optimization["solver_status"],
            recommendations=[],
        )

    donors = {
        (d.facility_id, d.medicine_id): d
        for d in request.donors
    }

    recipients = {
        (r.facility_id, r.medicine_id): r
        for r in request.recipients
    }

    routes = {
        (
            r.donor_facility_id,
            r.recipient_facility_id,
        ): r
        for r in request.routes
    }

    recommendations = []

    for allocation in optimization["allocations"]:

        donor_key = (
            allocation["donor_facility_id"],
            allocation["medicine_id"],
        )

        recipient_key = (
            allocation["recipient_facility_id"],
            allocation["medicine_id"],
        )

        route_key = allocation["route_key"]

        donor = donors[donor_key]
        recipient = recipients[recipient_key]
        route = routes[route_key]

        priority_score = recipient.risk_score

        if priority_score >= 80:
            priority = "CRITICAL"
        elif priority_score >= 60:
            priority = "HIGH"
        elif priority_score >= 40:
            priority = "MEDIUM"
        else:
            priority = "LOW"

        batch = allocation["batch"]
        quantity = allocation["quantity"]

        explanations = explain_allocation(
            donor,
            recipient,
            route,
            batch,
            quantity,
        )

        actions = generate_operational_actions(
            donor,
            recipient,
            route,
        )

        recommendations.append(
            RedistributionRecommendation(
                donor_facility_id=donor.facility_id,
                recipient_facility_id=recipient.facility_id,
                medicine_id=recipient.medicine_id,

                batch_id=allocation["batch_id"],

                recommended_quantity=quantity,

                recipient_risk_score=recipient.risk_score,
                recipient_stockout_probability_7d=(
                    recipient.stockout_probability_7d
                ),

                distance_km=route.distance_km,
                estimated_transit_days=(
                    route.estimated_transit_days
                ),
                transport_cost=route.transport_cost,

                priority=priority,
                recommendation_status="PROPOSED",

                explanation=explanations,
                operational_actions=actions,
            )
        )

    recommendations.sort(
        key=lambda item: (
            -item.recipient_risk_score,
            item.distance_km,
            item.donor_facility_id,
            item.recipient_facility_id,
        )
    )

    critical_count = sum(
        item.priority == "CRITICAL"
        for item in recommendations
    )

    high_count = sum(
        item.priority == "HIGH"
        for item in recommendations
    )

    return RedistributionResponse(
        status="SUCCESS",

        total_recommendations=len(recommendations),

        total_quantity_recommended=sum(
            item.recommended_quantity
            for item in recommendations
        ),

        critical_recommendations=critical_count,
        high_recommendations=high_count,

        solver_status=optimization["solver_status"],

        recommendations=recommendations,
    )