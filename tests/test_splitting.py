import pandas as pd
import numpy as np


def chronological_split(
    df,
    train_fraction=0.7,
    validation_fraction=0.15,
):
    df = df.copy()

    if "period" not in df.columns:
        raise ValueError("Missing 'period' column in dataframe.")

    periods = np.sort(df["period"].unique())
    n_periods = len(periods)

    if n_periods < 3:
        raise ValueError(
            f"At least 3 periods are required for splitting, found {n_periods}."
        )

    if not (0.0 < train_fraction < 1.0) or not (0.0 < validation_fraction < 1.0):
        raise ValueError("Fractions must be between 0 and 1.")

    if train_fraction + validation_fraction >= 1.0:
        raise ValueError(
            "Sum of train_fraction and validation_fraction must be less than 1.0."
        )

    train_end = max(
        1,
        min(
            n_periods - 2,
            int(n_periods * train_fraction),
        ),
    )

    validation_end = max(
        train_end + 1,
        min(
            n_periods - 1,
            int(
                n_periods
                * (train_fraction + validation_fraction)
            ),
        ),
    )

    train_periods = periods[:train_end]
    validation_periods = periods[train_end:validation_end]
    test_periods = periods[validation_end:]

    return {
        "train": df[df["period"].isin(train_periods)].reset_index(drop=True),
        "validation": df[df["period"].isin(validation_periods)].reset_index(drop=True),
        "test": df[df["period"].isin(test_periods)].reset_index(drop=True),
    }