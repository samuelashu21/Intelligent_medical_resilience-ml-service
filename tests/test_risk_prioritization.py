from app.risk.schemas import RiskObservation
from app.risk.prioritization import (
    prioritize_observation,
    prioritize_observations,
)


def make_observation(facility_id, **overrides):
    values = {
        "facility_id": facility_id,
        "medicine_id": "MED001",

        "quantity_on_hand": 100,
        "quantity_reserved": 10,
        "daily_consumption": 5,
        "safety_stock": 30,

        "stockout_probability_7d": 0.1,
        "stockout_probability_14d": 0.2,
        "stockout_probability_30d": 0.3,

        "forecast_daily_demand": 5,
        "historical_daily_demand": 5,
        "demand_std": 1,

        "criticality_score": 80,
        "is_essential_medicine": True,

        "facility_importance_score": 70,

        "supplier_reliability_score": 80,
        "supplier_delay_days": 5,

        "lead_time_days": 10,

        "anomaly_detected": False,
        "anomaly_severity": "NORMAL",

        "data_completeness": 1.0,
    }

    values.update(overrides)

    return RiskObservation(**values)


def test_prioritization_returns_result():
    obs = make_observation("FAC001")

    result = prioritize_observation(obs)

    assert result.facility_id == "FAC001"
    assert result.medicine_id == "MED001"
    assert 0 <= result.risk_score <= 100
    assert result.risk_category in {
        "CRITICAL", "HIGH", "MEDIUM", "LOW"
    }


def test_high_risk_facility_is_ranked_first():
    low_risk = make_observation(
        "FAC002",
        quantity_on_hand=1000,
        quantity_reserved=0,
        stockout_probability_7d=0.01,
        stockout_probability_14d=0.02,
        stockout_probability_30d=0.05,
        supplier_reliability_score=95,
        supplier_delay_days=0,
    )

    high_risk = make_observation(
        "FAC001",
        quantity_on_hand=10,
        quantity_reserved=5,
        stockout_probability_7d=0.95,
        stockout_probability_14d=0.98,
        stockout_probability_30d=0.99,
        supplier_reliability_score=20,
        supplier_delay_days=30,
    )

    results = prioritize_observations([
        low_risk,
        high_risk,
    ])

    assert results[0].facility_id == "FAC001"