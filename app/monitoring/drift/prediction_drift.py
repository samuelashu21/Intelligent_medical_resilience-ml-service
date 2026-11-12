import numpy as np

from app.monitoring.drift.data_drift import (
    detect_numerical_drift,
)


def monitor_prediction_drift(
    reference_predictions,
    current_predictions,
    prediction_name,
):

    result = detect_numerical_drift(
        reference_predictions,
        current_predictions,
    )

    return {
        "prediction_name": prediction_name,
        **result,
    }


def monitor_multiple_predictions(
    reference_data: dict,
    current_data: dict,
) -> list[dict]:

    results = []

    if set(reference_data) != set(current_data):
        raise ValueError(
            "Reference and current prediction names must match."
        )

    for name in reference_data:

        results.append(
            monitor_prediction_drift(
                reference_data[name],
                current_data[name],
                name,
            )
        )

    return results