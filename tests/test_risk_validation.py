import pytest

from app.risk.schemas import RiskObservation
from app.risk.validation import validate_observation


def test_invalid_anomaly_severity_is_rejected():

    with pytest.raises(ValueError):
        obs = RiskObservation(
            facility_id="FAC001",
            medicine_id="MED001",

            quantity_on_hand=100,
            quantity_reserved=10,
            daily_consumption=5,

            stockout_probability_7d=0.1,
            stockout_probability_14d=0.2,
            stockout_probability_30d=0.3,

            forecast_daily_demand=5,
            historical_daily_demand=5,

            criticality_score=80,
            facility_importance_score=70,
            supplier_reliability_score=80,

            lead_time_days=10,

            anomaly_severity="UNKNOWN",
        )

        validate_observation(obs)