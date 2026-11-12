from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class RiskObservation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facility_id: str
    medicine_id: str

    # Inventory
    quantity_on_hand: float = Field(ge=0)
    quantity_reserved: float = Field(ge=0)
    daily_consumption: float = Field(ge=0)
    safety_stock: float = Field(default=0, ge=0)

    # Phase 34: predicted stockout probabilities.
    stockout_probability_7d: float = Field(ge=0, le=1)
    stockout_probability_14d: float = Field(ge=0, le=1)
    stockout_probability_30d: float = Field(ge=0, le=1)

    # Phase 32: forecast demand.
    forecast_daily_demand: float = Field(ge=0)
    historical_daily_demand: float = Field(ge=0)
    demand_std: float = Field(default=0, ge=0)

    # Medicine criticality.
    is_essential_medicine: bool = False
    criticality_score: float = Field(ge=0, le=100)

    # Facility importance.
    facility_importance_score: float = Field(ge=0, le=100)
    service_population: Optional[int] = Field(default=None, ge=0)

    # Supplier reliability.
    supplier_reliability_score: float = Field(ge=0, le=100)
    supplier_delay_days: float = Field(default=0, ge=0)

    # Replenishment lead time.
    lead_time_days: float = Field(default=0, ge=0)

    # Phase 35: anomaly information.
    anomaly_detected: bool = False
    anomaly_severity: str = "NORMAL"
    anomaly_categories: list[str] = Field(default_factory=list)

    # Data completeness.
    data_completeness: float = Field(default=1.0, ge=0, le=1)

    # Optional mitigation context.
    incoming_quantity: float = Field(default=0, ge=0)


class RiskComponentScores(BaseModel):
    stockout: float
    demand: float
    inventory: float
    criticality: float
    facility: float
    supplier: float
    lead_time: float


class RiskPrioritizationResult(BaseModel):
    facility_id: str
    medicine_id: str

    risk_score: float
    risk_category: str

    components: RiskComponentScores

    confidence_indicator: float
    data_completeness: float

    critical_override: bool
    reasons: list[str]
    recommended_actions: list[str]

    model_version: str


class RiskPrioritizationRequest(BaseModel):
    observations: list[RiskObservation] = Field(min_length=1)


class RiskPrioritizationResponse(BaseModel):
    total_observations: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int

    results: list[RiskPrioritizationResult]