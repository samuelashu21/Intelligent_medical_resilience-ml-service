import pandas as pd
import numpy as np

from app.forecasting.config import (
    GROUP_COLUMNS,
    DATE_COLUMN,
    TARGET_COLUMN,
)
from app.forecasting.metrics import (
    evaluate_forecast,
)
from app.forecasting.training import (
    train_model,
)
from app.forecasting.baselines import (
    seasonal_naive_forecast,
    moving_average_forecast,
)


def compare_models(
    train_df,
    validation_df,
):
    # Initialize results with baseline evaluations
    results = evaluate_baselines(
        train_df,
        validation_df,
    )

    trained_models = {}

    for model_name in [
        "random_forest",
        "xgboost",
    ]:

        result = train_model(
            model_name,
            train_df,
            validation_df,
        )

        trained_models[model_name] = (
            result["model"]
        )

        results.append({
            "model": model_name,
            **result["metrics"],
        })

    comparison = pd.DataFrame(results)

    comparison = comparison.sort_values(
        by="mae",
        ascending=True,
    ).reset_index(drop=True)

    return comparison, trained_models


def evaluate_test_set(
    model,
    test_df,
    feature_columns,
    target_column,
):

    X_test = test_df[
        feature_columns
    ].fillna(0)

    y_test = test_df[
        target_column
    ]

    predictions = model.predict(
        X_test
    ).clip(min=0)

    metrics = evaluate_forecast(
        y_test,
        predictions,
    )

    return metrics, predictions


def evaluate_baselines(train_df, validation_df):

    predictions = {
        "seasonal_naive": [],
        "moving_average": [],
    }

    actuals = []

    train_groups = {
        key: group.sort_values(DATE_COLUMN)
        for key, group in train_df.groupby(
            GROUP_COLUMNS
        )
    }

    validation_groups = {
        key: group.sort_values(DATE_COLUMN)
        for key, group in validation_df.groupby(
            GROUP_COLUMNS
        )
    }

    for key, validation_group in validation_groups.items():

        history_group = train_groups.get(key)

        if history_group is None:
            history = []
        else:
            history = history_group[
                TARGET_COLUMN
            ].tolist()

        validation_values = validation_group[
            TARGET_COLUMN
        ].tolist()

        for actual in validation_values:

            seasonal_prediction = (
                seasonal_naive_forecast(
                    history,
                    horizon=1,
                )[0]
            )

            moving_prediction = (
                moving_average_forecast(
                    history,
                    horizon=1,
                )[0]
            )

            predictions["seasonal_naive"].append(
                seasonal_prediction
            )

            predictions["moving_average"].append(
                moving_prediction
            )

            actuals.append(float(actual))

            # Rolling one-step evaluation:
            # the actual observation becomes available
            # before the next month's forecast.
            history.append(float(actual))

    results = []

    for model_name, values in predictions.items():

        results.append({
            "model": model_name,
            **evaluate_forecast(
                actuals,
                values,
            ),
        })

    return results