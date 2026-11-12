import pytest

from app.monitoring.evaluation.forecasting import (
    evaluate_forecast,
)


def test_forecast_metrics():

    result = evaluate_forecast(
        [100, 110, 120],
        [105, 108, 118],
    )

    assert result["mae"] > 0
    assert result["rmse"] > 0
    assert result["wape"] >= 0
    assert result["sample_count"] == 3


def test_perfect_forecast():

    result = evaluate_forecast(
        [100, 110, 120],
        [100, 110, 120],
    )

    assert result["mae"] == 0
    assert result["rmse"] == 0
    assert result["wape"] == 0


def test_mismatched_lengths():

    with pytest.raises(ValueError):
        evaluate_forecast(
            [100, 110],
            [100],
        )


def test_negative_forecast_rejected():

    with pytest.raises(ValueError):
        evaluate_forecast(
            [100, 110],
            [100, -10],
        )