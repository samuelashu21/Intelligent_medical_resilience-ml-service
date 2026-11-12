from fastapi import APIRouter, Depends, HTTPException

from app.core.security import verify_ml_service_key

from app.schemas.stockout import (
    StockoutPredictionRequest,
    StockoutPredictionResponse,
)

from app.services.inference import predict_stockout

from app.services.prediction_logger import (
    prediction_context,
)


router = APIRouter(
    prefix="/stockout",
    tags=["Stockout Prediction"],
    dependencies=[Depends(verify_ml_service_key)],
)


@router.post(
    "/predict",
    response_model=StockoutPredictionResponse,
)
def predict_stockout_risk(
    request: StockoutPredictionRequest,
):

    try:

        with prediction_context(
            model_name="deterministic_baseline",
            model_version="0.1.0",
            facility_id=request.facility_id,
            medicine_id=request.medicine_id,
        ):

            return predict_stockout(request)

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )