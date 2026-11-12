import pandas as pd

from app.stockout.config import (
    GROUP_COLUMNS,
    DATE_COLUMN,
    FEATURE_COLUMNS,
)


REQUIRED_COLUMNS = (
    GROUP_COLUMNS
    + [
        DATE_COLUMN,
        "quantity_on_hand",
        "quantity_reserved",
        "quantity_available",
        "stockout_days_last_30",
        "stockout_days_last_90",
        "incoming_quantity",
        "replenishment_pending",
    ]
)


def load_stockout_dataset(path):

    df = pd.read_csv(path)

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing stockout dataset columns: {missing}"
        )

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN],
        errors="coerce",
    )

    for column in FEATURE_COLUMNS:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce",
            )

    df = df.dropna(
        subset=[
            *GROUP_COLUMNS,
            DATE_COLUMN,
        ]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    ).reset_index(drop=True)

    duplicate_keys = df.duplicated(
        subset=GROUP_COLUMNS + [DATE_COLUMN]
    )

    if duplicate_keys.any():

        raise ValueError(
            "Duplicate facility-medicine-date snapshots detected."
        )

    return df


def validate_inventory_values(df):

    numeric_columns = [
        "quantity_on_hand",
        "quantity_reserved",
        "quantity_available",
    ]

    for column in numeric_columns:

        if (df[column].dropna() < 0).any():

            raise ValueError(
                f"Negative inventory quantity in {column}"
            )

    return True