import pandas as pd

from app.stockout.features import (
    engineer_stockout_features,
)


def test_available_stock_calculation():

    df = pd.DataFrame({
        "facility_id": ["F1"],
        "medicine_id": ["M1"],
        "unit_code": ["UNIT"],
        "snapshot_date": ["2026-01-01"],
        "quantity_on_hand": [100],
        "quantity_reserved": [20],
        "amc": [300],
    })

    result = engineer_stockout_features(
        df
    )

    assert result.iloc[0][
        "quantity_available"
    ] == 80

    assert result.iloc[0][
        "daily_demand"
    ] == 10


def test_months_of_stock():

    df = pd.DataFrame({
        "facility_id": ["F1"],
        "medicine_id": ["M1"],
        "unit_code": ["UNIT"],
        "snapshot_date": ["2026-01-01"],
        "quantity_on_hand": [150],
        "quantity_reserved": [0],
        "amc": [300],
    })

    result = engineer_stockout_features(
        df
    )

    assert result.iloc[0][
        "months_of_stock"
    ] == 0.5