import pandas as pd

from app.stockout.labels import (
    create_future_stockout_labels,
)


def test_stockout_label_detects_future_zero_stock():

    dates = pd.date_range(
        "2026-01-01",
        periods=40,
        freq="D",
    )

    df = pd.DataFrame({
        "facility_id": ["F1"] * 40,
        "medicine_id": ["M1"] * 40,
        "unit_code": ["UNIT"] * 40,
        "snapshot_date": dates,
        "quantity_available": [100] * 10 + [0] * 30,
    })

    result = create_future_stockout_labels(
        df
    )

    first_label = result.iloc[0][
        "stockout_within_7d"
    ]

    assert first_label == 0

    row_before_stockout = result.iloc[8]

    assert row_before_stockout[
        "stockout_within_7d"
    ] == 1


def test_incomplete_future_horizon_is_unknown():

    dates = pd.date_range(
        "2026-01-01",
        periods=5,
        freq="D",
    )

    df = pd.DataFrame({
        "facility_id": ["F1"] * 5,
        "medicine_id": ["M1"] * 5,
        "unit_code": ["UNIT"] * 5,
        "snapshot_date": dates,
        "quantity_available": [100] * 5,
    })

    result = create_future_stockout_labels(
        df
    )

    assert pd.isna(
        result.iloc[0]["stockout_within_7d"]
    )