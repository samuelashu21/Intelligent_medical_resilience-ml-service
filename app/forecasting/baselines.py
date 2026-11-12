import numpy as np
import pandas as pd


def seasonal_naive_forecast(
    history,
    horizon=1,
    seasonal_period=12,
):

    values = list(
        pd.to_numeric(
            history,
            errors="coerce",
        ).dropna()
    )

    if not values:
        return [0.0] * horizon

    forecasts = []

    for step in range(horizon):

        seasonal_index = (
            len(values) + step - seasonal_period
        )

        if seasonal_index >= 0:

            prediction = values[seasonal_index]

        else:

            prediction = values[-1]

        forecasts.append(
            max(0.0, float(prediction))
        )

    return forecasts


def moving_average_forecast(
    history,
    horizon=1,
    window=3,
):

    values = list(
        pd.to_numeric(
            history,
            errors="coerce",
        ).dropna()
    )

    if not values:
        return [0.0] * horizon

    forecasts = []

    for _ in range(horizon):

        recent = values[-window:]

        prediction = float(
            np.mean(recent)
        )

        prediction = max(0.0, prediction)

        forecasts.append(prediction)

        values.append(prediction)

    return forecasts