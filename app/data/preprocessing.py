from pathlib import Path

import pandas as pd
import numpy as np

from app.data.contracts import (
    DAILY_CONSUMPTION_COLUMNS,
    MONTHLY_REPORT_COLUMNS,
    INVENTORY_SNAPSHOT_COLUMNS,
    REQUIRED_DAILY_COLUMNS,
    REQUIRED_MONTHLY_COLUMNS,
)

from app.data.quality import (
    validate_required_columns,
)


def load_csv(path, required_columns):
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    df = pd.read_csv(path)

    validate_required_columns(
        df,
        required_columns,
    )

    return df


def normalize_daily_consumption(df):
    df = df.copy()

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce",
    ).dt.normalize()

    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce",
    )

    if "stockout_days" not in df.columns:
        df["stockout_days"] = np.nan

    df["stockout_days"] = pd.to_numeric(
        df["stockout_days"],
        errors="coerce",
    )

    df["unit_code"] = (
        df["unit_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    for column in ["facility_id", "medicine_id"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    return df


def normalize_monthly_reports(df):
    df = df.copy()

    for column in [
        "year",
        "month",
        "opening_stock",
        "received_quantity",
        "consumed_quantity",
        "losses_quantity",
        "closing_stock",
        "stockout_days",
    ]:

        if column not in df.columns:
            df[column] = np.nan

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df["unit_code"] = (
        df["unit_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    df["status"] = (
        df["status"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    for column in ["facility_id", "medicine_id"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    return df


def normalize_inventory_snapshots(df):
    df = df.copy()

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce",
    ).dt.normalize()

    for column in [
        "quantity_on_hand",
        "quantity_reserved",
        "quantity_expired",
    ]:

        if column not in df.columns:
            df[column] = 0

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df["unit_code"] = (
        df["unit_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    for column in ["facility_id", "medicine_id"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    return df


def load_daily_consumption(path):
    return normalize_daily_consumption(
        load_csv(
            path,
            REQUIRED_DAILY_COLUMNS,
        )
    )


def load_monthly_reports(path):
    return normalize_monthly_reports(
        load_csv(
            path,
            REQUIRED_MONTHLY_COLUMNS,
        )
    )