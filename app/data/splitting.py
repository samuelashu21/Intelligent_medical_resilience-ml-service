import pandas as pd


def chronological_split(
    df,
    *,
    date_column="period",
    train_fraction=0.70,
    validation_fraction=0.15,
):
    if train_fraction <= 0 or validation_fraction <= 0:
        raise ValueError(
            "Split fractions must be positive."
        )

    if train_fraction + validation_fraction >= 1:
        raise ValueError(
            "Training and validation fractions must sum to less than 1."
        )

    df = df.copy()

    df[date_column] = pd.to_datetime(
        df[date_column],
        errors="coerce",
    )

    if df[date_column].isna().any():
        raise ValueError(
            "Invalid dates found in split dataset."
        )

    periods = sorted(
        df[date_column].drop_duplicates()
    )

    if len(periods) < 3:
        raise ValueError(
            "At least three unique periods are required."
        )

    train_end = max(
        1,
        int(len(periods) * train_fraction),
    )

    validation_end = max(
        train_end + 1,
        int(
            len(periods)
            * (train_fraction + validation_fraction)
        ),
    )

    validation_end = min(
        validation_end,
        len(periods) - 1,
    )

    train_periods = periods[:train_end]

    validation_periods = periods[
        train_end:validation_end
    ]

    test_periods = periods[
        validation_end:
    ]

    train = df[
        df[date_column].isin(train_periods)
    ].copy()

    validation = df[
        df[date_column].isin(validation_periods)
    ].copy()

    test = df[
        df[date_column].isin(test_periods)
    ].copy()

    return {
        "train": train,
        "validation": validation,
        "test": test,
        "split_dates": {
            "train_start": str(train_periods[0].date()),
            "train_end": str(train_periods[-1].date()),
            "validation_start": str(validation_periods[0].date()),
            "validation_end": str(validation_periods[-1].date()),
            "test_start": str(test_periods[0].date()),
            "test_end": str(test_periods[-1].date()),
        },
    }