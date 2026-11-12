from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class DonorBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str

    quantity_on_hand: int = Field(ge=0)
    quantity_reserved: int = Field(default=0, ge=0)

    expiry_days: int = Field(ge=0)

    # Estimated number of days needed for transport and receipt.
    transit_days: int = Field(default=0, ge=0)

    # Only approved, usable stock is eligible.
    approved: bool = True
    quarantined: bool = False
    recalled: bool = False


class DonorStock(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facility_id: str
    medicine_id: str

    organization_id: str

    daily_demand: float = Field(ge=0)

    minimum_stock: int = Field(default=0, ge=0)
    safety_stock: int = Field(default=0, ge=0)

    # This must be derived from eligible, unexpired inventory.
    batches: list[DonorBatch] = Field(default_factory=list)


class RecipientDemand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facility_id: str
    medicine_id: str

    organization_id: str

    quantity_on_hand: int = Field(ge=0)
    quantity_reserved: int = Field(default=0, ge=0)

    incoming_confirmed_quantity: int = Field(default=0, ge=0)

    daily_demand: float = Field(ge=0)
    target_coverage_days: int = Field(default=60, ge=1)

    risk_score: float = Field(ge=0, le=100)

    stockout_probability_7d: float = Field(ge=0, le=1)
    criticality_score: float = Field(ge=0, le=100)

    is_essential_medicine: bool = False

    anomaly_detected: bool = False


class RouteInformation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    donor_facility_id: str
    recipient_facility_id: str

    distance_km: float = Field(ge=0)
    estimated_transit_days: int = Field(default=0, ge=0)

    transport_cost: float = Field(default=0, ge=0)

    route_available: bool = True

    # Maximum quantity that can be moved on this route/trip.
    vehicle_capacity: int = Field(default=0, ge=0)


class RedistributionRequest(BaseModel):
    donors: list[DonorStock] = Field(min_length=1)
    recipients: list[RecipientDemand] = Field(min_length=1)
    routes: list[RouteInformation] = Field(min_length=1)

    minimum_remaining_shelf_life_days: int = Field(default=90, ge=0)

    # Optional cap on the number of active transfer recommendations.
    maximum_recommendations: Optional[int] = Field(default=None, ge=1)


class RedistributionRecommendation(BaseModel):
    donor_facility_id: str
    recipient_facility_id: str
    medicine_id: str

    batch_id: str

    recommended_quantity: int

    recipient_risk_score: float
    recipient_stockout_probability_7d: float

    distance_km: float
    estimated_transit_days: int
    transport_cost: float

    priority: str
    recommendation_status: str

    explanation: list[str]
    operational_actions: list[str]


class RedistributionResponse(BaseModel):
    status: str

    total_recommendations: int
    total_quantity_recommended: int

    critical_recommendations: int
    high_recommendations: int

    solver_status: str

    recommendations: list[RedistributionRecommendation]