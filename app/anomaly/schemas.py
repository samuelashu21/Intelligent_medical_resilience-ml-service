from typing import Any

from pydantic import BaseModel


class AnomalyObservation(BaseModel):

    facility_id: str

    medicine_id: str

    unit_code: str

    observation_date: str

    quantity_on_hand: float

    quantity_reserved: float

    consumed_quantity: float

    received_quantity: float

    adjustment_quantity: float

    lead_time_days: float

    days_since_last_receipt: float = 0

    stockout_days: float = 0

    reporting_gap_days: float = 0


class AnomalyDetectionRequest(BaseModel):

    observations: list[AnomalyObservation]


class AnomalyResult(BaseModel):

    facility_id: str

    medicine_id: str

    observation_date: str

    is_ml_anomaly: bool

    anomaly_category: str

    severity: str

    anomaly_severity_score: float | None

    explanations: list[str]


class AnomalyDetectionResponse(BaseModel):

    total_observations: int

    anomalies_detected: int

    results: list[AnomalyResult]