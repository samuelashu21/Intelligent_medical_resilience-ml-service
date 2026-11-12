import pandas as pd
import pytest

from app.anomaly.dataset import (
    validate_anomaly_dataset,
)


def test_valid_anomaly_dataset():

    df = pd.DataFrame({
        "quantity_on_hand": [100],
        "quantity_reserved": [20],
        "consumed_quantity": [5],
        "received_quantity": [10],
        "adjustment_quantity": [-2],
        "lead_time_days": [14],
        "days_since_last_receipt": [5],
        "stockout_days": [0],
        "reporting_gap_days": [1],
    })

    assert validate_anomaly_dataset(df)


def test_reserved_stock_cannot_exceed_stock():

    df = pd.DataFrame({
        "quantity_on_hand": [10],
        "quantity_reserved": [20],
        "consumed_quantity": [5],
        "received_quantity": [10],
        "adjustment_quantity": [0],
        "lead_time_days": [14],
        "days_since_last_receipt": [5],
        "stockout_days": [0],
        "reporting_gap_days": [1],
    })

    with pytest.raises(ValueError):

        validate_anomaly_dataset(df)


def test_negative_adjustment_is_valid():

    df = pd.DataFrame({
        "quantity_on_hand": [100],
        "quantity_reserved": [20],
        "consumed_quantity": [5],
        "received_quantity": [10],
        "adjustment_quantity": [-15],
        "lead_time_days": [14],
        "days_since_last_receipt": [5],
        "stockout_days": [0],
        "reporting_gap_days": [1],
    })

    assert validate_anomaly_dataset(df)