import pandas as pd

from app.forecasting.training import (
    build_temporal_folds,
)


def test_temporal_folds_do_not_train_on_future_data():

    df = pd.DataFrame({
        "period": pd.date_range(
            "2024-01-01",
            periods=12,
            freq="MS",
        ),
        "estimated_demand": range(12),
    })

    folds = build_temporal_folds(
        df,
        n_splits=3,
    )

    assert len(folds) == 3

    for train, validation in folds:

        assert (
            train["period"].max()
            < validation["period"].min()
        )