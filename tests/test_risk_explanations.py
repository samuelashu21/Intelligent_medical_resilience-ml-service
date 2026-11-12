from app.risk.schemas import RiskObservation

from app.risk.explanations import (
    generate_risk_reasons,
    generate_recommended_actions,
)


def test_high_risk_reasons_are_explained():

    obs = RiskObservation(
        facility_id="FAC001",
        medicine_id="MED001",

        quantity_on_hand=10,
        quantity_reserved=0,
        daily_consumption=5,
        safety_stock=30,

        stockout_probability_7d=0.90,
        stockout_probability_14d=0.95,
        stockout_probability_30d=0.99,

        forecast_daily_demand=8,
        historical_daily_demand=5,
        demand_std=2,

        criticality_score=95,
        is_essential_medicine=True,

        facility_importance_score=90,

        supplier_reliability_score=20,
        supplier_delay_days=30,

        lead_time_days=45,

        anomaly_detected=True,
        anomaly_severity="HIGH",

        data_completeness=0.95,
    )

    components = {
        "stockout": 95,
        "demand": 80,
        "inventory": 95,
        "criticality": 95,
        "facility": 90,
        "supplier": 90,
        "lead_time": 95,
    }

    reasons = generate_risk_reasons(obs, components)

    assert len(reasons) > 0
    assert any("stockout" in reason.lower() for reason in reasons)

    actions = generate_recommended_actions(
        obs,
        "CRITICAL",
        components,
    )

    assert len(actions) > 0
    assert any("district" in action.lower() for action in actions)