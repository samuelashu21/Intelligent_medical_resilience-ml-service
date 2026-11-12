from fastapi import APIRouter, HTTPException

from app.redistribution.schemas import (
    RedistributionRequest,
    RedistributionResponse,
)

from app.redistribution.validation import (
    validate_redistribution_request,
)

from app.redistribution.recommendations import (
    build_recommendations,
)


router = APIRouter(
    prefix="/api/v1/redistribution",
    tags=["Intelligent Redistribution"],
)


@router.post(
    "/optimize",
    response_model=RedistributionResponse,
)
def optimize_redistribution_endpoint(
    request: RedistributionRequest,
):

    try:
        validate_redistribution_request(request)

        return build_recommendations(request)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Redistribution optimization failed.",
        ) from exc