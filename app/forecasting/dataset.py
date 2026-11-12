import pandas as pd

from app.forecasting.config import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    GROUP_COLUMNS,
    DATE_COLUMN,
)


def load_forecasting_dataset(path):

    df = pd.read_csv(path)

    required = (
        FEATURE_COLUMNS
        + GROUP_COLUMNS
        + [DATE_COLUMN, TARGET_COLUMN]
    )

    missing = [
        column
        for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing forecasting columns: {missing}"
        )

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN],
        errors="coerce",
    )

    df[TARGET_COLUMN] = pd.to_numeric(
        df[TARGET_COLUMN],
        errors="coerce",
    )

    for column in FEATURE_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df = df.dropna(
        subset=[
            DATE_COLUMN,
            TARGET_COLUMN,
            *GROUP_COLUMNS,
        ]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    ).reset_index(drop=True)

    if (df[TARGET_COLUMN] < 0).any():
        raise ValueError(
            "Demand target cannot be negative."
        )

    return df


def prepare_model_matrices(df):

    X = df[FEATURE_COLUMNS].copy()

    y = df[TARGET_COLUMN].copy()

    X = X.fillna(0)

    return X, y


def validate_forecasting_groups(df):

    group_sizes = (
        df.groupby(GROUP_COLUMNS)
        .size()
        .reset_index(name="observations")
    )

    return group_sizes