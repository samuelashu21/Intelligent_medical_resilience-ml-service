import pandas as pd
import pytest

from app.forecasting.dataset import (
    load_forecasting_dataset,
)


def test_missing_forecasting_column(tmp_path):

    path = tmp_path / "invalid.csv"

    pd.DataFrame({
        "facility_id": ["F1"],
        "medicine_id": ["M1"],
    }).to_csv(
        path,
        index=False,
    )

    with pytest.raises(ValueError):
        load_forecasting_dataset(path)