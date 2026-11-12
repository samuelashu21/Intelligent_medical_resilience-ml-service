import joblib
import pandas as pd

from app.anomaly.config import (
    DATE_COLUMN,
    ANOMALY_FEATURES,
    ARTIFACT_DIR,
)

from app.anomaly.models import (
    create_isolation_forest,
)


def chronological_split(
    df,
    train_fraction=0.80,
):

    df = df.sort_values(
        DATE_COLUMN
    ).copy()

    dates = sorted(
        df[DATE_COLUMN].dropna().unique()
    )

    if len(dates) < 10:

        raise ValueError(
            "At least 10 distinct dates are required."
        )

    if not 0 < train_fraction < 1:

        raise ValueError(
            "Invalid train fraction."
        )

    boundary = dates[
        int(len(dates) * train_fraction)
    ]

    train = df[
        df[DATE_COLUMN] < boundary
    ].copy()

    test = df[
        df[DATE_COLUMN] >= boundary
    ].copy()

    if train.empty or test.empty:

        raise ValueError(
            "Chronological split produced an empty partition."
        )

    return train, test


def train_anomaly_model(
    df,
    feature_columns,
    contamination=0.03,
):

    X = df[feature_columns]

    model = create_isolation_forest(
        contamination=contamination
    )

    model.fit(X)

    return model


def save_anomaly_model(
    model,
    model_name,
):

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = (
        ARTIFACT_DIR
        / f"{model_name}.joblib"
    )

    joblib.dump(
        {
            "model": model,
            "feature_columns": ANOMALY_FEATURES,
            "model_name": model_name,
        },
        path,
    )

    return path