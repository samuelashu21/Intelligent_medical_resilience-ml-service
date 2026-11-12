import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
)


def evaluate_forecast(
    y_true,
    y_pred,
) -> dict:

    actual = np.asarray(y_true, dtype=float)
    predicted = np.asarray(y_pred, dtype=float)

    if actual.ndim != 1 or predicted.ndim != 1:
        raise ValueError("Forecast arrays must be one-dimensional.")

    if len(actual) != len(predicted):
        raise ValueError(
            "Actual and predicted lengths must match."
        )

    if len(actual) == 0:
        raise ValueError("Forecast evaluation data is empty.")

    if not np.isfinite(actual).all():
        raise ValueError("Actual values contain non-finite values.")

    if not np.isfinite(predicted).all():
        raise ValueError("Predictions contain non-finite values.")

    if (actual < 0).any() or (predicted < 0).any():
        raise ValueError(
            "Demand forecasts and actual demand must be non-negative."
        )

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    denominator = np.abs(actual).sum()

    if denominator > 0:
        wape = (
            np.abs(actual - predicted).sum()
            / denominator
        )
    else:
        wape = float("nan")

    bias = (
        predicted.sum() - actual.sum()
    ) / max(actual.sum(), 1e-8)

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "wape": float(wape),
        "forecast_bias": float(bias),
        "sample_count": int(len(actual)),
    }


def compare_forecasting_models(
    results: dict,
) -> list[dict]:

    comparison = []

    for model_name, values in results.items():

        metrics = evaluate_forecast(
            values["actual"],
            values["predicted"],
        )

        comparison.append({
            "model_name": model_name,
            **metrics,
        })

    return sorted(
        comparison,
        key=lambda item: (
            float("inf")
            if not np.isfinite(item["wape"])
            else item["wape"]
        ),
    )