import numpy as np
import pandas as pd

from app.forecasting.models import (
    create_random_forest,
    create_xgboost,
)


def test_random_forest_training():

    X = pd.DataFrame({
        "month": [1, 2, 3, 4, 5, 6],
        "lag_1": [10, 12, 15, 17, 20, 22],
    })

    y = np.array([
        12, 15, 17, 20, 22, 25
    ])

    model = create_random_forest({
        "n_estimators": 20,
        "max_depth": 4,
    })

    model.fit(X, y)

    predictions = model.predict(X)

    assert len(predictions) == len(y)
    assert np.isfinite(predictions).all()


def test_xgboost_training():

    X = pd.DataFrame({
        "month": [1, 2, 3, 4, 5, 6],
        "lag_1": [10, 12, 15, 17, 20, 22],
    })

    y = np.array([
        12, 15, 17, 20, 22, 25
    ])

    model = create_xgboost({
        "n_estimators": 20,
        "max_depth": 2,
    })

    model.fit(X, y)

    predictions = model.predict(X)

    assert len(predictions) == len(y)
    assert np.isfinite(predictions).all()