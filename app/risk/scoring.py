from app.risk.config import (
    RISK_WEIGHTS,
    RISK_THRESHOLDS,
    CRITICALITY_OVERRIDE,
)
from app.risk.schemas import RiskObservation

from app.risk.components import calculate_all_components, clamp


def calculate_weighted_risk(components: dict) -> float:
    score = sum(
        components[name] * weight
        for name, weight in RISK_WEIGHTS.items()
    )

    return round(clamp(score), 2)


def determine_risk_category(score: float) -> str:
    if score >= RISK_THRESHOLDS["CRITICAL"]:
        return "CRITICAL"

    if score >= RISK_THRESHOLDS["HIGH"]:
        return "HIGH"

    if score >= RISK_THRESHOLDS["MEDIUM"]:
        return "MEDIUM"

    return "LOW"


def apply_critical_overrides(
    obs: RiskObservation,
    components: dict,
    score: float,
) -> tuple[float, str, bool]:

    available = (
        obs.quantity_on_hand
        - obs.quantity_reserved
    )

    # Negative available inventory is an urgent integrity and
    # supply issue, particularly for clinically critical medicines.
    negative_available_override = (
        available < 0
        and obs.criticality_score >= CRITICALITY_OVERRIDE
    )

    critical_anomaly_override = (
        obs.anomaly_detected
        and obs.anomaly_severity == "CRITICAL"
        and obs.criticality_score >= CRITICALITY_OVERRIDE
    )

    if negative_available_override or critical_anomaly_override:
        return 100.0, "CRITICAL", True

    category = determine_risk_category(score)

    return score, category, False


def calculate_risk_score(
    obs: RiskObservation,
) -> tuple[dict, float, str, bool]:

    components = calculate_all_components(obs)

    score = calculate_weighted_risk(components)

    score, category, override = apply_critical_overrides(
        obs,
        components,
        score,
    )

    return components, score, category, override