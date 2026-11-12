import pandas as pd

from app.data.quality import (
    count_missing_values,
    count_duplicate_keys,
    validate_nonnegative,
)


def test_missing_value_count():

    df = pd.DataFrame({
        "quantity": [10, None, 20],
    })

    result = count_missing_values(df)

    assert result["quantity"] == 1


def test_duplicate_detection():

    df = pd.DataFrame({
        "facility_id": ["F1", "F1", "F2"],
        "medicine_id": ["M1", "M1", "M2"],
        "period": ["2026-01", "2026-01", "2026-01"],
    })

    duplicates = count_duplicate_keys(
        df,
        [
            "facility_id",
            "medicine_id",
            "period",
        ],
    )

    assert duplicates == 2


def test_negative_quantity_detection():

    df = pd.DataFrame({
        "quantity": [10, -5, 20],
    })

    result = validate_nonnegative(
        df,
        ["quantity"],
    )

    assert result["quantity"] == 1