import numpy as np
import pandas as pd

from app.forecasting.config import (
    FEATURE_COLUMNS,
    GROUP_COLUMNS,
    TARGET_COLUMN,
    DATE_COLUMN,
)


def build_next_month_features(
    history,
    next_period,
):

    history = history.sort_values(
        DATE_COLUMN
    )

    demand = history[
        TARGET_COLUMN
    ].dropna().astype(float).tolist()

    if not demand:
        raise ValueError(
            "At least one historical demand value is required."
        )

    period = pd.Timestamp(next_period)

    def lag_value(lag):

        if len(demand) >= lag:
            return demand[-lag]

        return 0.0

    recent = demand[-3:]

    features = {
        "year": period.year,
        "month": period.month,
        "quarter": period.quarter,
        "days_in_month": period.days_in_month,

        "month_sin": np.sin(
            2 * np.pi * period.month / 12
        ),

        "month_cos": np.cos(
            2 * np.pi * period.month / 12
        ),

        "lag_1": lag_value(1),
        "lag_2": lag_value(2),
        "lag_3": lag_value(3),
        "lag_6": lag_value(6),
        "lag_12": lag_value(12),

        "rolling_mean_3": float(
            np.mean(recent)
        ),

        "rolling_std_3": (
            float(np.std(recent, ddof=1))
            if len(recent) >= 2
            else 0.0
        ),

        "previous_stockout_days": 0.0,
        "report_completeness": 0.0,
    }

    return pd.DataFrame(
        [features],
        columns=FEATURE_COLUMNS,
    )


def forecast_facility_medicine(
    model,
    history,
    horizon=3,
):

    if horizon < 1:
        raise ValueError(
            "Forecast horizon must be at least 1."
        )

    history = history.copy()

    history[DATE_COLUMN] = pd.to_datetime(
        history[DATE_COLUMN]
    )

    history = history.sort_values(
        DATE_COLUMN
    ).reset_index(drop=True)

    if history.empty:
        raise ValueError(
            "Historical data is empty."
        )

    if history[TARGET_COLUMN].dropna().empty:
        raise ValueError(
            "Historical demand is missing."
        )

    predictions = []

    last_period = history[DATE_COLUMN].max()

    for step in range(1, horizon + 1):

        next_period = (
            last_period + pd.DateOffset(months=step)
        )

        features = build_next_month_features(
            history,
            next_period,
        )

        prediction = float(
            model.predict(features)[0]
        )

        prediction = max(
            0.0,
            prediction,
        )

        predictions.append({
            "period": next_period.strftime("%Y-%m"),
            "predicted_demand": prediction,
        })

        new_row = {
            DATE_COLUMN: next_period,
            TARGET_COLUMN: prediction,
        }

        history = pd.concat(
            [
                history,
                pd.DataFrame([new_row]),
            ],
            ignore_index=True,
        )

    return predictions