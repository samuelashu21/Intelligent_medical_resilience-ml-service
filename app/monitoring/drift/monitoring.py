from app.monitoring.config import (
    DRIFT_P_VALUE_THRESHOLD,
    DRIFT_EFFECT_SIZE_THRESHOLD,
    MINIMUM_DRIFT_ROWS,
)

from app.monitoring.drift.data_drift import (
    detect_numerical_drift,
)


def monitor_features(
    reference_features: dict,
    current_features: dict,
) -> list[dict]:

    if set(reference_features) != set(current_features):
        raise ValueError(
            "Reference and current feature names must match."
        )

    results = []

    for feature_name in reference_features:

        reference = reference_features[feature_name]
        current = current_features[feature_name]

        if (
            len(reference) < MINIMUM_DRIFT_ROWS
            or len(current) < MINIMUM_DRIFT_ROWS
        ):
            results.append({
                "feature_name": feature_name,
                "drift_detected": False,
                "status": "INSUFFICIENT_DATA",
                "reference_count": len(reference),
                "current_count": len(current),
            })

            continue

        result = detect_numerical_drift(
            reference,
            current,
            p_value_threshold=DRIFT_P_VALUE_THRESHOLD,
            psi_threshold=DRIFT_EFFECT_SIZE_THRESHOLD,
        )

        results.append({
            "feature_name": feature_name,
            "status": "DRIFT_DETECTED"
            if result["drift_detected"]
            else "STABLE",
            **result,
        })

    return results