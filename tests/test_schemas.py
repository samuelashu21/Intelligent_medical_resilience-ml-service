from datetime import date
from decimal import Decimal

import pytest

from app.schemas.forecasting import (
    ForecastRequest,
    ConsumptionObservation,
)

from app.schemas.stockout import (
    StockoutPredictionRequest,
)

from app.schemas.anomaly import (
    ConsumptionAnomalyRequest,
)


def test_forecast_request_valid():

    request = ForecastRequest(
        facility_id="facility-001",
        medicine_id="medicine-001",
        unit_code="TABLET",
        observations=[
            ConsumptionObservation(
                period=date(2026, 1, 1),
                quantity=Decimal("100"),
            ),
            ConsumptionObservation(
                period=date(2026, 2, 1),
                quantity=Decimal("110"),
            ),
            ConsumptionObservation(
                period=date(2026, 3, 1),
                quantity=Decimal("120"),
            ),
        ],
        horizon_days=30,
    )

    assert request.horizon_days == 30


def test_forecast_request_rejects_duplicate_dates():

    with pytest.raises(ValueError):

        ForecastRequest(
            facility_id="facility-001",
            medicine_id="medicine-001",
            unit_code="TABLET",
            observations=[
                ConsumptionObservation(
                    period=date(2026, 1, 1),
                    quantity=Decimal("100"),
                ),
                ConsumptionObservation(
                    period=date(2026, 1, 1),
                    quantity=Decimal("110"),
                ),
                ConsumptionObservation(
                    period=date(2026, 2, 1),
                    quantity=Decimal("120"),
                ),
            ],
        )


def test_stockout_request_valid():

    request = StockoutPredictionRequest(
        facility_id="facility-001",
        medicine_id="medicine-001",
        current_stock=1000,
        reserved_stock=100,
        daily_demand=30,
        lead_time_days=10,
    )

    assert request.current_stock == 1000


def test_anomaly_request_valid():

    request = ConsumptionAnomalyRequest(
        facility_id="facility-001",
        medicine_id="medicine-001",
        historical_quantities=[
            100,
            105,
            98,
            110,
            102,
        ],
        observation_dates=[
            date(2026, 1, 1),
            date(2026, 1, 2),
            date(2026, 1, 3),
            date(2026, 1, 4),
            date(2026, 1, 5),
        ],
    )

    assert len(request.historical_quantities) == 5