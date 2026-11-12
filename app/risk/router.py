from fastapi import APIRouter, HTTPException

from app.risk.schemas import (
    RiskPrioritizationRequest,
    RiskPrioritizationResponse,
)

from app.risk.prioritization import prioritize_observations


router = APIRouter(
    prefix="/api/v1/risk",
    tags=["Risk Prioritization"],
)


@router.post(
    "/prioritize",
    response_model=RiskPrioritizationResponse,
)
def prioritize_risks(
    request: RiskPrioritizationRequest,
):

    try:
        results = prioritize_observations(
            request.observations
        )

        counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
        }

        for result in results:
            counts[result.risk_category] += 1

        return RiskPrioritizationResponse(
            total_observations=len(results),

            critical_count=counts["CRITICAL"],
            high_count=counts["HIGH"],
            medium_count=counts["MEDIUM"],
            low_count=counts["LOW"],

            results=results,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Risk prioritization failed.",
        ) from exc