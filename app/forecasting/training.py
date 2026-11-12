from pathlib import Path

import joblib

from app.forecasting.config import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    ARTIFACT_DIR,
)

from app.forecasting.models import (
    create_random_forest,
    create_xgboost,
)

from app.forecasting.metrics import (
    evaluate_forecast,
)

import itertools

import pandas as pd

from app.forecasting.models import (
    create_random_forest,
    create_xgboost,
)

from app.forecasting.config import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    DATE_COLUMN,
)

from app.forecasting.metrics import (
    calculate_mae,
)



def train_model(
    model_name,
    train_df,
    validation_df,
):

    X_train = train_df[
        FEATURE_COLUMNS
    ].fillna(0)

    y_train = train_df[
        TARGET_COLUMN
    ]

    X_validation = validation_df[
        FEATURE_COLUMNS
    ].fillna(0)

    y_validation = validation_df[
        TARGET_COLUMN
    ]

    if model_name == "random_forest":

        model = create_random_forest()

    elif model_name == "xgboost":

        model = create_xgboost()

    else:

        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    model.fit(
        X_train,
        y_train,
    )

    predictions = model.predict(
        X_validation
    )

    predictions = predictions.clip(
        min=0
    )

    metrics = evaluate_forecast(
        y_validation,
        predictions,
    )

    return {
        "model_name": model_name,
        "model": model,
        "metrics": metrics,
        "validation_predictions": predictions,
    }


def save_model(model, model_name, version="v1"):

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = (
        ARTIFACT_DIR
        / f"{model_name}_{version}.joblib"
    )

    joblib.dump(
        model,
        path,
    )

    return path




def build_temporal_folds(
    df,
    date_column=DATE_COLUMN,
    n_splits=3,
):

    periods = sorted(
        pd.to_datetime(
            df[date_column]
        ).unique()
    )

    if len(periods) < n_splits + 2:
        raise ValueError(
            "Insufficient unique periods for temporal tuning."
        )

    folds = []

    for fold_index in range(n_splits):

        validation_end = len(periods) - (
            n_splits - fold_index - 1
        )

        validation_start = validation_end - 1

        train_periods = periods[:validation_start]

        validation_periods = periods[
            validation_start:validation_end
        ]

        train_fold = df[
            df[date_column].isin(train_periods)
        ]

        validation_fold = df[
            df[date_column].isin(validation_periods)
        ]

        if train_fold.empty or validation_fold.empty:
            continue

        folds.append((
            train_fold,
            validation_fold,
        ))

    return folds


def tune_model(
    model_name,
    train_df,
    parameter_grid=None,
):

    if model_name == "random_forest":

        parameter_grid = parameter_grid or {
            "n_estimators": [200, 400],
            "max_depth": [8, 12, None],
            "min_samples_leaf": [1, 2, 4],
        }

        model_factory = create_random_forest

    elif model_name == "xgboost":

        parameter_grid = parameter_grid or {
            "n_estimators": [200, 400],
            "max_depth": [3, 5, 7],
            "learning_rate": [0.03, 0.05],
            "min_child_weight": [1, 3],
        }

        model_factory = create_xgboost

    else:
        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    folds = build_temporal_folds(
        train_df,
        n_splits=3,
    )

    parameter_names = list(
        parameter_grid.keys()
    )

    candidates = list(
        itertools.product(
            *[
                parameter_grid[name]
                for name in parameter_names
            ]
        )
    )

    results = []

    for candidate in candidates:

        parameters = dict(
            zip(
                parameter_names,
                candidate,
            )
        )

        fold_errors = []

        for fold_train, fold_validation in folds:

            model = model_factory(
                parameters
            )

            model.fit(
                fold_train[FEATURE_COLUMNS].fillna(0),
                fold_train[TARGET_COLUMN],
            )

            predictions = model.predict(
                fold_validation[FEATURE_COLUMNS].fillna(0)
            )

            predictions = predictions.clip(
                min=0
            )

            fold_errors.append(
                calculate_mae(
                    fold_validation[TARGET_COLUMN],
                    predictions,
                )
            )

        results.append({
            "parameters": parameters,
            "mean_validation_mae": float(
                sum(fold_errors) / len(fold_errors)
            ),
        })

    results.sort(
        key=lambda item: item["mean_validation_mae"]
    )

    return results[0], results