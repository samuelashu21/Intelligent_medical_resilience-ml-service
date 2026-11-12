from app.risk.schemas import (
    RiskObservation,
    RiskComponentScores,
    RiskPrioritizationResult,
)

from app.risk.validation import validate_observation
from app.risk.scoring import calculate_risk_score

from app.risk.explanations import (
    generate_risk_reasons,
    generate_recommended_actions,
)

from app.risk.config import RISK_SCORE_VERSION


def prioritize_observation(
    obs: RiskObservation,
) -> RiskPrioritizationResult:

    validate_observation(obs)

    components, score, category, override = calculate_risk_score(obs)

    reasons = generate_risk_reasons(
        obs,
        components,
    )

    actions = generate_recommended_actions(
        obs,
        category,
        components,
    )

    return RiskPrioritizationResult(
        facility_id=obs.facility_id,
        medicine_id=obs.medicine_id,

        risk_score=score,
        risk_category=category,

        components=RiskComponentScores(**components),

        # This is a data completeness indicator, not a calibrated
        # statistical confidence or probability.
        confidence_indicator=round(
            obs.data_completeness * 100,
            2,
        ),

        data_completeness=obs.data_completeness,

        critical_override=override,

        reasons=reasons,
        recommended_actions=actions,

        model_version=RISK_SCORE_VERSION,
    )


def prioritize_observations(
    observations: list[RiskObservation],
) -> list[RiskPrioritizationResult]:

    results = [
        prioritize_observation(obs)
        for obs in observations
    ]

    # Highest risk first. Use facility and medicine IDs as stable
    # tie-breakers for reproducible results.
    results.sort(
        key=lambda result: (
            -result.risk_score,
            result.facility_id,
            result.medicine_id,
        )
    )

    return results