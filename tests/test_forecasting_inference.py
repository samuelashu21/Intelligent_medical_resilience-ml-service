import pandas as pd

from app.forecasting.forecasting import (
    build_next_month_features,
    forecast_facility_medicine,
)


class DummyModel:

    def predict(self, X):

        return [50.0] * len(X)


def sample_history():

    return pd.DataFrame({
        "period": pd.date_range(
            "2025-01-01",
            periods=15,
            freq="MS",
        ),
        "estimated_demand": [
            20, 25, 30, 35, 40,
            45, 50, 55, 60, 65,
            70, 75, 80, 85, 90,
        ],
    })


def test_next_month_feature_generation():

    history = sample_history()

    features = build_next_month_features(
        history,
        "2026-04-01",
    )

    assert len(features) == 1
    assert features.iloc[0]["month"] == 4
    assert features.iloc[0]["lag_1"] == 90


def test_recursive_forecast():

    history = sample_history()

    predictions = forecast_facility_medicine(
        DummyModel(),
        history,
        horizon=3,
    )

    assert len(predictions) == 3

    assert predictions[0]["period"] == "2026-04"
    assert predictions[1]["period"] == "2026-05"
    assert predictions[2]["period"] == "2026-06"

    assert all(
        item["predicted_demand"] == 50.0
        for item in predictions
    )