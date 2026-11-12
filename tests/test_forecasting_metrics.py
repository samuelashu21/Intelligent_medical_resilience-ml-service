import pytest

from app.forecasting.metrics import (
    calculate_mae,
    calculate_rmse,
    calculate_wape,
    calculate_bias,
    evaluate_forecast,
)


def test_mae():

    assert calculate_mae(
        [100, 200, 300],
        [110, 180, 330],
    ) == pytest.approx(20.0)


def test_rmse():

    assert calculate_rmse(
        [100, 200],
        [110, 180],
    ) == pytest.approx(
        (250.0) ** 0.5
    )


def test_wape():

    assert calculate_wape(
        [100, 200],
        [110, 180],
    ) == pytest.approx(10.0)


def test_bias():

    assert calculate_bias(
        [100, 200],
        [110, 180],
    ) == pytest.approx(-3.333333, rel=1e-5)


def test_zero_actual_demand():

    assert calculate_wape(
        [0, 0],
        [0, 0],
    ) is None

    assert calculate_bias(
        [0, 0],
        [0, 0],
    ) is None


def test_evaluation_metrics():

    result = evaluate_forecast(
        [100, 200],
        [100, 200],
    )

    assert result["mae"] == 0
    assert result["rmse"] == 0
    assert result["wape"] == 0
    assert result["bias_percent"] == 0