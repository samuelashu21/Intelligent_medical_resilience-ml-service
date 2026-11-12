from app.forecasting.baselines import (
    seasonal_naive_forecast,
    moving_average_forecast,
)


def test_seasonal_naive_uses_previous_year():

    history = list(range(1, 25))

    predictions = seasonal_naive_forecast(
        history,
        horizon=1,
    )

    assert predictions == [13.0]


def test_moving_average_forecast():

    history = [10, 20, 30]

    predictions = moving_average_forecast(
        history,
        horizon=2,
        window=3,
    )

    assert predictions == [20.0, 20.0]


def test_baseline_handles_empty_history():

    assert seasonal_naive_forecast(
        [],
        horizon=2,
    ) == [0.0, 0.0]

    assert moving_average_forecast(
        [],
        horizon=2,
    ) == [0.0, 0.0]