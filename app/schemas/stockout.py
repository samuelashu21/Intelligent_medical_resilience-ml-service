from datetime import date

from pydantic import BaseModel, Field


class StockoutPredictionRequest(BaseModel):

    facility_id: str

    medicine_id: str

    current_stock: float = Field(ge=0)

    reserved_stock: float = Field(default=0, ge=0)

    daily_demand: float = Field(ge=0)

    lead_time_days: int = Field(default=0, ge=0)

    safety_stock: float = Field(default=0, ge=0)

    forecast_horizon_days: int = Field(
        default=30,
        ge=1,
        le=365,
    )


class StockoutHorizonRisk(BaseModel):

    horizon_days: int

    risk_probability: float = Field(
        ge=0,
        le=1,
    )

    risk_level: str


class StockoutPredictionResponse(BaseModel):

    facility_id: str

    medicine_id: str

    available_stock: float = Field(ge=0)

    expected_stockout_date: date | None = None

    risk_predictions: list[StockoutHorizonRisk]

    model_name: str

    model_version: str

    generated_at: str