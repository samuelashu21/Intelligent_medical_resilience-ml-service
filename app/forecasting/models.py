from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor

from app.forecasting.config import RANDOM_STATE


def create_random_forest(params=None):

    default_params = {
        "n_estimators": 400,
        "max_depth": 12,
        "min_samples_split": 4,
        "min_samples_leaf": 2,
        "max_features": 0.9,
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
    }

    if params:
        default_params.update(params)

    return RandomForestRegressor(
        **default_params
    )


def create_xgboost(params=None):

    default_params = {
        "n_estimators": 500,
        "max_depth": 6,
        "learning_rate": 0.03,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "reg_alpha": 0.1,
        "reg_lambda": 2.0,
        "objective": "reg:squarederror",
        "eval_metric": "mae",
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
    }

    if params:
        default_params.update(params)

    return XGBRegressor(
        **default_params
    )