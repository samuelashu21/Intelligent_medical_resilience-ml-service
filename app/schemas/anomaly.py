from datetime import date

from pydantic import BaseModel, Field


class ConsumptionAnomalyRequest(BaseModel):

    facility_id: str

    medicine_id: str

    historical_quantities: list[float] = Field(
        min_length=5,
        max_length=1000,
    )

    observation_dates: list[date] = Field(
        min_length=5,
        max_length=1000,
    )

    contamination: float = Field(
        default=0.05,
        gt=0,
        lt=0.5,
    )


class AnomalyPoint(BaseModel):

    observation_date: date

    quantity: float

    is_anomaly: bool

    anomaly_score: float


class ConsumptionAnomalyResponse(BaseModel):

    facility_id: str

    medicine_id: str

    anomalies: list[AnomalyPoint]

    anomaly_count: int

    model_name: str

    model_version: str

    generated_at: str