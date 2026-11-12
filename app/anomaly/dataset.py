import pandas as pd

from app.anomaly.config import (
    REQUIRED_COLUMNS,
    GROUP_COLUMNS,
    DATE_COLUMN,
)


def load_anomaly_dataset(path):

    df = pd.read_csv(path)

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN],
        errors="coerce",
    )

    numeric_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in GROUP_COLUMNS
        and column != DATE_COLUMN
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Add optional columns with default values if they are missing from the dataset
    OPTIONAL_COLUMNS = {
        "days_since_last_receipt": 0,
        "stockout_days": 0,
        "reporting_gap_days": 0,
    }

    for column, default in OPTIONAL_COLUMNS.items():

        if column not in df.columns:
            df[column] = default

    df = df.dropna(
        subset=[
            *GROUP_COLUMNS,
            DATE_COLUMN,
        ]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    ).reset_index(drop=True)

    duplicate_mask = df.duplicated(
        subset=GROUP_COLUMNS + [DATE_COLUMN],
        keep=False,
    )

    if duplicate_mask.any():

        raise ValueError(
            "Duplicate facility-medicine-date observations detected."
        )

    return df


def validate_anomaly_dataset(df):

    nonnegative_columns = [
        "quantity_on_hand",
        "quantity_reserved",
        "consumed_quantity",
        "received_quantity",
        "lead_time_days",
        "days_since_last_receipt",
        "stockout_days",
        "reporting_gap_days",
    ]

    for column in nonnegative_columns:

        values = df[column].dropna()

        if (values < 0).any():

            raise ValueError(
                f"Negative values detected in {column}"
            )

    if (
        df["quantity_reserved"]
        > df["quantity_on_hand"]
    ).any():

        raise ValueError(
            "Reserved inventory exceeds on-hand inventory."
        )

    return True