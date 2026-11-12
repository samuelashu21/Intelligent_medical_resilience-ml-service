from datetime import datetime, timedelta, timezone

import numpy as np

from app.schemas.forecasting import (
    ForecastRequest,
    ForecastResponse,
    ForecastPoint,
)

from app.schemas.stockout import (
    StockoutPredictionRequest,
    StockoutPredictionResponse,
    StockoutHorizonRisk,
)

from app.schemas.anomaly import (
    ConsumptionAnomalyRequest,
    ConsumptionAnomalyResponse,
    AnomalyPoint,
)


MODEL_VERSION = "0.1.0"


def baseline_forecast(
    request: ForecastRequest,
) -> ForecastResponse:

    quantities = np.array(
        [
            float(item.quantity)
            for item in request.observations
        ],
        dtype=float,
    )

    if not np.isfinite(quantities).all():
        raise ValueError(
            "Consumption observations must be finite."
        )

     # The current Phase 30 contract uses monthly
    # consumption observations.
    average_monthly_consumption = float(
      quantities.mean()
     )

    # Approximate daily demand using a 30-day month.
    daily_average = average_monthly_consumption / 30.0 

    # A deliberately simple baseline.
    # Future phases will replace this with validated
    # forecasting models and demand corrections.
    predictions = []

    start_date = datetime.now(
        timezone.utc
    ).date()

    for day in range(1, request.horizon_days + 1):

        forecast_date = (
            start_date + timedelta(days=day)
        )

        predictions.append(
            ForecastPoint(
                forecast_date=forecast_date,
                predicted_quantity=round(
                    daily_average,
                    3,
                ),
            )
        )

    return ForecastResponse(
        facility_id=request.facility_id,
        medicine_id=request.medicine_id,
        unit_code=request.unit_code,
        model_name="baseline",
        model_version=MODEL_VERSION,
        forecast_horizon_days=request.horizon_days,
        predictions=predictions,
        total_predicted_demand=round(
            daily_average * request.horizon_days,
            3,
        ),
        generated_at=datetime.now(
            timezone.utc
        ).isoformat(),
    )


def predict_stockout(
    request: StockoutPredictionRequest,
) -> StockoutPredictionResponse:

    available_stock = max(
        request.current_stock - request.reserved_stock,
        0,
    )

    expected_stockout_date = None

    if request.daily_demand > 0:

        days_until_stockout = (
            available_stock / request.daily_demand
        )

        expected_stockout_date = (
            datetime.now(timezone.utc).date()
            + timedelta(days=int(days_until_stockout))
        )

    risk_predictions = []

    for horizon in [7, 14, 30]:

        if horizon > request.forecast_horizon_days:
            continue

        projected_demand = (
            request.daily_demand * horizon
        )

        # This is a deterministic baseline rule, not
        # a statistically calibrated probability.
        risk = (
            1.0
            if available_stock <= projected_demand
            else 0.0
        )

        if risk >= 1.0:
            risk_level = "HIGH"
        else:
            risk_level = "LOW"

        risk_predictions.append(
            StockoutHorizonRisk(
                horizon_days=horizon,
                risk_probability=risk,
                risk_level=risk_level,
            )
        )

    return StockoutPredictionResponse(
        facility_id=request.facility_id,
        medicine_id=request.medicine_id,
        available_stock=available_stock,
        expected_stockout_date=expected_stockout_date,
        risk_predictions=risk_predictions,
        model_name="deterministic_baseline",
        model_version=MODEL_VERSION,
        generated_at=datetime.now(
            timezone.utc
        ).isoformat(),
    )


def detect_consumption_anomalies(
    request: ConsumptionAnomalyRequest,
) -> ConsumptionAnomalyResponse:

    if len(request.historical_quantities) != len(
        request.observation_dates
    ):
        raise ValueError(
            "Observation dates and quantities must have equal lengths."
        )

    values = np.array(
        request.historical_quantities,
        dtype=float,
    )

    if not np.isfinite(values).all():
        raise ValueError(
            "Consumption quantities must be finite."
        )

    if np.any(values < 0):
        raise ValueError(
            "Consumption quantities cannot be negative."
        )

    mean = float(np.mean(values))

    std = float(np.std(values))

    if std == 0:
        scores = np.zeros(len(values))
    else:
        scores = np.abs(values - mean) / std

    # Simple standardized-distance baseline.
    threshold = 3.0

    anomalies = []

    for observation_date, quantity, score in zip(
        request.observation_dates,
        values,
        scores,
    ):

        is_anomaly = bool(score > threshold)

        anomalies.append(
            AnomalyPoint(
                observation_date=observation_date,
                quantity=float(quantity),
                is_anomaly=is_anomaly,
                anomaly_score=round(
                    float(score),
                    4,
                ),
            )
        )

    return ConsumptionAnomalyResponse(
        facility_id=request.facility_id,
        medicine_id=request.medicine_id,
        anomalies=anomalies,
        anomaly_count=sum(
            item.is_anomaly
            for item in anomalies
        ),
        model_name="standard_score_baseline",
        model_version=MODEL_VERSION,
        generated_at=datetime.now(
            timezone.utc
        ).isoformat(),
    )