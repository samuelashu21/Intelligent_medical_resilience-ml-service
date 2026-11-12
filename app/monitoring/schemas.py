from typing import Optional

from pydantic import BaseModel, Field


class EvaluationResult(BaseModel):
    model_name: str
    model_version: str

    evaluation_type: str

    sample_count: int

    metrics: dict[str, float]

    status: str

    warnings: list[str] = Field(default_factory=list)


class DriftResult(BaseModel):
    feature_name: str

    reference_count: int
    current_count: int

    statistic: float
    p_value: Optional[float] = None

    drift_detected: bool

    method: str


class ModelHealth(BaseModel):
    model_name: str
    model_version: str

    status: str

    last_evaluation: Optional[str] = None

    drift_detected: bool = False

    warnings: list[str] = Field(default_factory=list)


class MonitoringReport(BaseModel):
    generated_at: str

    overall_status: str

    model_results: list[EvaluationResult]

    drift_results: list[DriftResult]

    warnings: list[str]