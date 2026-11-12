from fastapi import APIRouter, Depends, HTTPException

from app.core.security import verify_ml_service_key

from app.schemas.anomaly import (
    ConsumptionAnomalyRequest,
    ConsumptionAnomalyResponse,
)

from app.services.inference import (
    detect_consumption_anomalies,
)

from app.services.prediction_logger import (
    prediction_context,
)


router = APIRouter(
    prefix="/anomaly",
    tags=["Consumption Anomaly Detection"],
    dependencies=[Depends(verify_ml_service_key)],
)


@router.post(
    "/detect",
    response_model=ConsumptionAnomalyResponse,
)
def detect_anomalies(
    request: ConsumptionAnomalyRequest,
):

    try:

        with prediction_context(
            model_name="standard_score_baseline",
            model_version="0.1.0",
            facility_id=request.facility_id,
            medicine_id=request.medicine_id,
        ):

            return detect_consumption_anomalies(request)

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )