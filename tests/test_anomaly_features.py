import pandas as pd

from app.anomaly.features import (
    engineer_anomaly_features,
)


def test_available_stock():

    df = pd.DataFrame({
        "facility_id": ["F1"],
        "medicine_id": ["M1"],
        "unit_code": ["UNIT"],
        "observation_date": ["2026-01-01"],
        "quantity_on_hand": [100],
        "quantity_reserved": [20],
        "consumed_quantity": [10],
        "received_quantity": [0],
        "adjustment_quantity": [0],
        "lead_time_days": [14],
    })

    result = engineer_anomaly_features(df)

    assert result.iloc[0][
        "quantity_available"
    ] == 80


def test_feature_engineering_preserves_records():

    df = pd.DataFrame({
        "facility_id": ["F1", "F1"],
        "medicine_id": ["M1", "M1"],
        "unit_code": ["UNIT", "UNIT"],
        "observation_date": [
            "2026-01-01",
            "2026-01-02",
        ],
        "quantity_on_hand": [100, 90],
        "quantity_reserved": [10, 10],
        "consumed_quantity": [5, 10],
        "received_quantity": [0, 0],
        "adjustment_quantity": [0, 0],
        "lead_time_days": [14, 14],
    })

    result = engineer_anomaly_features(df)

    assert len(result) == 2