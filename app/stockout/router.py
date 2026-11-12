from fastapi import (
    APIRouter,
    HTTPException,
)

from app.stockout.schemas import (
    StockoutPredictionRequest,
    StockoutPredictionResponse,
)

from app.stockout.inference import (
    predict_stockout,
)


router = APIRouter(
    prefix="/api/v1/stockout",
    tags=["Stockout Prediction"],
)


@router.post(
    "/predict",
    response_model=StockoutPredictionResponse,
)
def stockout_prediction(
    request: StockoutPredictionRequest,
):

    try:

        result = predict_stockout(
            features=request.features,
            available_stock=request.available_stock,
            daily_demand=request.daily_demand,
            incoming_quantity=request.incoming_quantity,
        )

        return {
            "facility_id": request.facility_id,
            "medicine_id": request.medicine_id,
            "unit_code": request.unit_code,
            **result,
        }

    except FileNotFoundError as exc:

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )

    except (ValueError, KeyError) as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )