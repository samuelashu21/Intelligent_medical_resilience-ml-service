import pandas as pd

from app.stockout.config import HORIZONS

from app.stockout.training import (
    train_stockout_model,
)


def compare_stockout_models(
    train_df,
    validation_df,
):

    results = []

    trained_models = {}

    for horizon in HORIZONS:

        for model_name in [
            "random_forest",
            "xgboost",
        ]:

            result = train_stockout_model(
                model_name=model_name,
                train_df=train_df,
                validation_df=validation_df,
                horizon=horizon,
            )

            key = f"{model_name}_{horizon}d"

            trained_models[key] = result["model"]

            results.append({
                "model": model_name,
                "horizon_days": horizon,
                **result["metrics"],
            })

    comparison = pd.DataFrame(results)

    comparison = comparison.sort_values(
        by=[
            "horizon_days",
            "pr_auc",
            "recall",
        ],
        ascending=[
            True,
            False,
            False,
        ],
        na_position="last",
    )

    return comparison, trained_models