from sklearn.ensemble import RandomForestClassifier

from xgboost import XGBClassifier

from app.stockout.config import RANDOM_STATE


def create_random_forest(params=None):

    defaults = {
        "n_estimators": 400,
        "max_depth": 12,
        "min_samples_split": 4,
        "min_samples_leaf": 2,
        "max_features": "sqrt",
        "class_weight": "balanced",
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
    }

    if params:
        defaults.update(params)

    return RandomForestClassifier(
        **defaults
    )


def create_xgboost(
    params=None,
    scale_pos_weight=1.0,
):

    defaults = {
        "n_estimators": 400,
        "max_depth": 5,
        "learning_rate": 0.04,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "min_child_weight": 2,
        "reg_alpha": 0.1,
        "reg_lambda": 2.0,
        "objective": "binary:logistic",
        "eval_metric": "aucpr",
        "scale_pos_weight": scale_pos_weight,
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
    }

    if params:
        defaults.update(params)

    return XGBClassifier(
        **defaults
    )