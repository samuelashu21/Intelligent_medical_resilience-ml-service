import numpy as np
import pandas as pd

from app.anomaly.config import (
    GROUP_COLUMNS,
    DATE_COLUMN,
    ANOMALY_FEATURES,
)


def calculate_mad(series):

    median = series.median()

    return (
        (series - median).abs()
    ).median()


def engineer_anomaly_features(df):

    df = df.copy()

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    ).reset_index(drop=True)

    # Current available stock.
    df["quantity_available"] = (
        df["quantity_on_hand"]
        - df["quantity_reserved"]
    )

    if (df["quantity_available"] < 0).any():

        raise ValueError(
            "Negative available stock detected."
        )

    # Approximate daily consumption.
    df["daily_consumption"] = (
        df["consumed_quantity"]
    )

    grouped = df.groupby(
        GROUP_COLUMNS,
        sort=False,
    )

    # Use previous observations only to construct
    # historical reference features.
    df["consumption_median_3m"] = (
        grouped["consumed_quantity"]
        .transform(
            lambda s: s.shift(1).rolling(
                90,
                min_periods=14,
            ).median()
        )
    )

    df["consumption_mad_3m"] = (
        grouped["consumed_quantity"]
        .transform(
            lambda s: s.shift(1).rolling(
                90,
                min_periods=14,
            ).apply(
                calculate_mad,
                raw=False,
            )
        )
    )

    # Ratios.
    baseline = df[
        "consumption_median_3m"
    ].replace(0, np.nan)

    df["consumption_ratio"] = (
        df["consumed_quantity"] / baseline
    )

    df["receipt_ratio"] = (
        df["received_quantity"]
        / (
            df["consumed_quantity"]
            + 1.0
        )
    )

    df["adjustment_ratio"] = (
        df["adjustment_quantity"].abs()
        / (
            df["quantity_on_hand"].abs()
            + 1.0
        )
    )

    # Approximate months of stock.
    df["months_of_stock"] = np.where(
        df["consumed_quantity"] > 0,
        (
            df["quantity_available"]
            / df["consumed_quantity"]
        ) * (1 / 30),
        np.nan,
    )

    # Fill missing optional features with NaN.
    # Model imputation will be fitted on training data.
    for column in ANOMALY_FEATURES:

        if column not in df.columns:

            df[column] = np.nan

    return df