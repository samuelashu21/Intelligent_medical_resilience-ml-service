from app.risk.schemas import RiskObservation
from app.risk.components import (
    calculate_stockout_risk,
    calculate_inventory_risk,
    calculate_supplier_risk,
    calculate_all_components,
)


def make_observation(**overrides):
    values = {
        "facility_id": "FAC001",
        "medicine_id": "MED001",

        "quantity_on_hand": 100,
        "quantity_reserved": 10,
        "daily_consumption": 5,
        "safety_stock": 30,

        "stockout_probability_7d": 0.10,
        "stockout_probability_14d": 0.20,
        "stockout_probability_30d": 0.30,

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


def test_stockout_risk_is_normalized():
    obs = make_observation()

    score = calculate_stockout_risk(obs)

    assert 0 <= score <= 100


def test_high_stockout_probability_increases_risk():
    low = make_observation(
        stockout_probability_7d=0.05,
        stockout_probability_14d=0.10,
        stockout_probability_30d=0.15,
    )

    high = make_observation(
        stockout_probability_7d=0.90,
        stockout_probability_14d=0.95,
        stockout_probability_30d=0.99,
    )

    assert calculate_stockout_risk(high) > calculate_stockout_risk(low)


def test_low_inventory_increases_risk():
    normal = make_observation(
        quantity_on_hand=500,
        quantity_reserved=0,
    )

    low = make_observation(
        quantity_on_hand=10,
        quantity_reserved=5,
    )

    assert calculate_inventory_risk(low) > calculate_inventory_risk(normal)


def test_unreliable_supplier_increases_risk():
    reliable = make_observation(
        supplier_reliability_score=95,
        supplier_delay_days=0,
    )

    unreliable = make_observation(
        supplier_reliability_score=20,
        supplier_delay_days=30,
    )

    assert calculate_supplier_risk(unreliable) > calculate_supplier_risk(reliable)


def test_all_components_are_normalized():
    obs = make_observation()

    components = calculate_all_components(obs)

    assert len(components) == 7

    for score in components.values():
        assert 0 <= score <= 100