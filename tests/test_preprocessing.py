import pandas as pd

from app.data.preprocessing import (
    normalize_monthly_reports,
)


def test_monthly_report_normalization():

    df = pd.DataFrame({
        "facility_id": [" F1 "],
        "medicine_id": [" M1 "],
        "year": [2026],
        "month": [1],
        "consumed_quantity": ["100"],
        "unit_code": [" tablet "],
        "status": ["approved"],
    })

    result = normalize_monthly_reports(df)

    assert result.iloc[0]["facility_id"] == "F1"

    assert result.iloc[0]["medicine_id"] == "M1"

    assert result.iloc[0]["unit_code"] == "TABLET"

    assert result.iloc[0]["consumed_quantity"] == 100

    assert result.iloc[0]["status"] == "APPROVED"