from app.risk.schemas import RiskObservation
from app.risk.scoring import (
    calculate_weighted_risk,
    determine_risk_category,
    calculate_risk_score,
)


def make_observation(**overrides):
    values = {
        "facility_id": "FAC001",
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


def test_weighted_score_is_normalized():
    components = {
        "stockout": 80,
        "demand": 70,
        "inventory": 90,
        "criticality": 100,
        "facility": 80,
        "supplier": 60,
        "lead_time": 75,
    }

    score = calculate_weighted_risk(components)

    assert 0 <= score <= 100


def test_risk_categories():
    assert determine_risk_category(90) == "CRITICAL"
    assert determine_risk_category(70) == "HIGH"
    assert determine_risk_category(50) == "MEDIUM"
    assert determine_risk_category(20) == "LOW"


def test_critical_medicine_negative_available_stock_triggers_override():
    obs = make_observation(
        quantity_on_hand=10,
        quantity_reserved=20,
        criticality_score=95,
    )

    components, score, category, override = calculate_risk_score(obs)

    assert score == 100
    assert category == "CRITICAL"
    assert override is True


def test_noncritical_negative_available_stock_does_not_use_critical_override():
    obs = make_observation(
        quantity_on_hand=10,
        quantity_reserved=20,
        criticality_score=40,
    )

    components, score, category, override = calculate_risk_score(obs)

    assert override is False
    assert score < 100 or category == "CRITICAL"