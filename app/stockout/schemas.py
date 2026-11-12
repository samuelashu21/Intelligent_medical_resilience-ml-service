from typing import Any

from pydantic import (
    BaseModel,
    Field,
)


class StockoutPredictionRequest(BaseModel):

    facility_id: str

    medicine_id: str

    unit_code: str

    features: dict[str, Any]

    available_stock: float = Field(
        ge=0
    )

    daily_demand: float = Field(
        ge=0
    )

    incoming_quantity: float = Field(
        default=0,
        ge=0,
    )


class StockoutHorizonResult(BaseModel):

    probability: float = Field(
        ge=0,
        le=1,
    )

    risk_level: str

    threshold: float

    predicted_stockout: bool


class StockoutPredictionResponse(BaseModel):

    facility_id: str

    medicine_id: str

    unit_code: str

    stockout_risk: dict[str, StockoutHorizonResult]

    overall_risk: str

    recommended_action: str

    coverage_days: float | None