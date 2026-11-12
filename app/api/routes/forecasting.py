from fastapi import APIRouter, Depends, HTTPException

from app.core.security import verify_ml_service_key

from app.schemas.forecasting import (
    ForecastRequest,
    ForecastResponse,
)

from app.services.inference import baseline_forecast

from app.services.prediction_logger import (
    prediction_context,
)


router = APIRouter(
    prefix="/forecasting",
    tags=["Forecasting"],
    dependencies=[Depends(verify_ml_service_key)],
)


@router.post(
    "/predict",
    response_model=ForecastResponse,
)
def forecast_demand(
    request: ForecastRequest,
):

    try:

        with prediction_context(
            model_name="baseline",
            model_version="0.1.0",
            facility_id=request.facility_id,
            medicine_id=request.medicine_id,
        ):

            return baseline_forecast(request)

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )