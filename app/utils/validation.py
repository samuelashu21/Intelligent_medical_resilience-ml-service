import numpy as np


def validate_numeric_array(
    values,
    *,
    name="values",
    allow_negative=False,
):
    array = np.asarray(
        values,
        dtype=float,
    )

    if array.ndim != 1:
        raise ValueError(
            f"{name} must be one-dimensional."
        )

    if len(array) == 0:
        raise ValueError(
            f"{name} cannot be empty."
        )

    if not np.isfinite(array).all():
        raise ValueError(
            f"{name} contains invalid numeric values."
        )

    if not allow_negative and np.any(array < 0):
        raise ValueError(
            f"{name} cannot contain negative values."
        )

    return array


def validate_forecast_horizon(
    horizon,
    *,
    maximum=365,
):
    if not isinstance(horizon, int):
        raise ValueError(
            "Forecast horizon must be an integer."
        )

    if horizon < 1 or horizon > maximum:
        raise ValueError(
            f"Forecast horizon must be between 1 and {maximum}."
        )

    return horizon