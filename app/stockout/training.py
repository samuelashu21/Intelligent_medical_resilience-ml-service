import numpy as np
import pandas as pd

from app.stockout.config import (
    DATE_COLUMN,
    FEATURE_COLUMNS,
    TARGET_COLUMNS,
)

from app.stockout.models import (
    create_random_forest,
    create_xgboost,
)

from app.stockout.metrics import (
    evaluate_stockout_predictions,
)


def chronological_stockout_split(
    df,
    train_fraction=0.70,
    validation_fraction=0.15,
    purge_days=30,
):

    periods = sorted(
        pd.to_datetime(
            df[DATE_COLUMN]
        ).dropna().unique()
    )

    if len(periods) < 10:
        raise ValueError(
            "At least 10 unique snapshot dates are required."
        )

    if (
        train_fraction <= 0
        or validation_fraction <= 0
        or train_fraction + validation_fraction >= 1
    ):
        raise ValueError(
            "Invalid split fractions."
        )

    n = len(periods)

    train_boundary = periods[
        max(1, int(n * train_fraction))
    ]

    validation_boundary = periods[
        max(
            2,
            int(
                n * (
                    train_fraction
                    + validation_fraction
                )
            ),
        )
    ]

    train_cutoff = (
        pd.Timestamp(train_boundary)
        - pd.Timedelta(days=purge_days)
    )

    validation_cutoff = (
        pd.Timestamp(validation_boundary)
        - pd.Timedelta(days=purge_days)
    )

    train = df[
        df[DATE_COLUMN] < train_cutoff
    ].copy()

    validation = df[
        (
            df[DATE_COLUMN] >= train_boundary
        )
        &
        (
            df[DATE_COLUMN] < validation_cutoff
        )
    ].copy()

    test = df[
        df[DATE_COLUMN] >= validation_boundary
    ].copy()

    if train.empty or validation.empty or test.empty:

        raise ValueError(
            "Insufficient dates after applying the 30-day purge gap. "
            "Collect more historical data or use a justified "
            "alternative evaluation design."
        )

    return train, validation, test


def calculate_class_weight_ratio(y):

    positives = int((y == 1).sum())

    negatives = int((y == 0).sum())

    if positives == 0:
        return 1.0

    return max(
        1.0,
        negatives / positives,
    )


def train_stockout_model(
    model_name,
    train_df,
    validation_df,
    horizon,
    threshold=0.5,
):

    target = f"stockout_within_{horizon}d"

    train = train_df.dropna(
        subset=[target]
    )

    validation = validation_df.dropna(
        subset=[target]
    )

    if train.empty or validation.empty:
        raise ValueError(
            f"No labeled observations for {horizon}-day prediction."
        )

    y_train = train[target].astype(int)

    y_validation = validation[target].astype(int)

    if y_train.nunique() < 2:
        raise ValueError(
            f"Training data for {horizon} days has only one class."
        )

    X_train = train[
        FEATURE_COLUMNS
    ].fillna(-1)

    X_validation = validation[
        FEATURE_COLUMNS
    ].fillna(-1)

    if model_name == "random_forest":

        model = create_random_forest()

    elif model_name == "xgboost":

        model = create_xgboost(
            scale_pos_weight=calculate_class_weight_ratio(
                y_train
            )
        )

    else:

        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    model.fit(
        X_train,
        y_train,
    )

    probabilities = model.predict_proba(
        X_validation
    )[:, 1]

    metrics = evaluate_stockout_predictions(
        y_validation,
        probabilities,
        threshold=threshold,
    )

    return {
        "model": model,
        "metrics": metrics,
        "validation_probabilities": probabilities,
        "validation_actual": y_validation,
    }