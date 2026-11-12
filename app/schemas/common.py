from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ServiceResponse(BaseModel):

    success: bool = True

    message: str

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    data: dict[str, Any] | None = None


class ModelMetadata(BaseModel):

    model_name: str

    model_version: str

    algorithm: str

    trained_at: datetime | None = None

    features: list[str] = Field(default_factory=list)

    metrics: dict[str, float] = Field(default_factory=dict)


class PredictionMetadata(BaseModel):

    prediction_id: str

    model_name: str

    model_version: str

    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    inference_duration_ms: float | None = None