from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ConsumptionObservation(BaseModel):

    period: date

    quantity: Decimal = Field(
        ge=0,
        decimal_places=3,
    )

    stockout_days: int = Field(
        default=0,
        ge=0,
        le=31,
    )


class ForecastRequest(BaseModel):

    facility_id: str

    medicine_id: str

    unit_code: str = Field(
        min_length=1,
        max_length=30,
    )

    observations: list[ConsumptionObservation] = Field(
        min_length=3,
        max_length=1000,
    )

    horizon_days: int = Field(
        default=30,
        ge=1,
        le=365,
    )

    model_name: Literal[
        "baseline",
        "random_forest",
        "xgboost",
        "lstm",
    ] = "baseline"

    @model_validator(mode="after")
    def validate_periods(self):

        periods = [
            observation.period
            for observation in self.observations
        ]

        if len(periods) != len(set(periods)):
            raise ValueError(
                "Duplicate observation dates are not allowed."
            )

        if periods != sorted(periods):
            raise ValueError(
                "Observations must be ordered chronologically."
            )

        return self


class ForecastPoint(BaseModel):

    forecast_date: date

    predicted_quantity: float = Field(ge=0)

    lower_bound: float | None = Field(
        default=None,
        ge=0,
    )

    upper_bound: float | None = Field(
        default=None,
        ge=0,
    )


class ForecastResponse(BaseModel):

    facility_id: str

    medicine_id: str

    unit_code: str

    model_name: str

    model_version: str

    forecast_horizon_days: int

    predictions: list[ForecastPoint]

    total_predicted_demand: float = Field(ge=0)

    generated_at: str