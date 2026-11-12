import numpy as np
import pandas as pd

from app.stockout.config import (
    GROUP_COLUMNS,
    DATE_COLUMN,
    FEATURE_COLUMNS,
)


def engineer_stockout_features(df):

    df = df.copy()

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    ).reset_index(drop=True)

    # Calculate available stock from authoritative
    # on-hand and reservation quantities.
    df["quantity_available"] = (
        df["quantity_on_hand"]
        - df["quantity_reserved"]
    )

    if (df["quantity_available"] < 0).any():
        raise ValueError(
            "Reserved stock cannot exceed on-hand stock."
        )

    # Daily demand from average monthly consumption.
    if "amc" in df.columns:

        df["daily_demand"] = (
            df["amc"].clip(lower=0) / 30.0
        )

    else:

        df["daily_demand"] = np.nan

    # Months of stock.
    df["months_of_stock"] = np.where(
        df["amc"] > 0,
        df["quantity_available"] / df["amc"],
        np.nan,
    )

    # Calendar features.
    dates = df[DATE_COLUMN]

    df["month"] = dates.dt.month
    df["quarter"] = dates.dt.quarter
    df["days_in_month"] = dates.dt.days_in_month

    # Optional historical consumption series.
    if "consumed_quantity" in df.columns:

        df["consumed_quantity"] = pd.to_numeric(
            df["consumed_quantity"],
            errors="coerce",
        )

        grouped = df.groupby(
            GROUP_COLUMNS
        )["consumed_quantity"]

        df["consumption_mean_3m"] = grouped.transform(
            lambda s: s.shift(1).rolling(
                3,
                min_periods=1,
            ).mean()
        )

        df["consumption_mean_6m"] = grouped.transform(
            lambda s: s.shift(1).rolling(
                6,
                min_periods=1,
            ).mean()
        )

        df["consumption_std_3m"] = grouped.transform(
            lambda s: s.shift(1).rolling(
                3,
                min_periods=2,
            ).std()
        )

        df["consumption_trend_3m"] = (
            df["consumption_mean_3m"]
            - df["consumption_mean_6m"]
        )

    # A missing stockout history is unknown, not zero.
    optional_columns = [
        "stockout_days_last_30",
        "stockout_days_last_90",
        "consumption_mean_3m",
        "consumption_mean_6m",
        "consumption_std_3m",
        "consumption_trend_3m",
        "lead_time_days",
        "replenishment_pending",
        "incoming_quantity",
        "days_since_last_receipt",
        "minimum_stock",
        "safety_stock",
        "days_to_expiry",
        "near_expiry_quantity",
        "report_completeness",
    ]

    for column in optional_columns:

        if column not in df.columns:
            df[column] = np.nan

    # Preserve unknown values for imputation within
    # the training pipeline, rather than assuming zero.
    for column in FEATURE_COLUMNS:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    return df