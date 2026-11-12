import numpy as np
import pandas as pd

from app.stockout.models import (
    create_random_forest,
    create_xgboost,
)


def sample_data():

    X = pd.DataFrame({
        "stock": [
            100, 90, 80, 20, 10, 5,
            110, 95, 70, 15, 8, 2,
        ],
        "demand": [
            5, 10, 15, 20, 25, 30,
            4, 12, 16, 22, 28, 35,
        ],
    })

    y = np.array([
        0, 0, 0, 1, 1, 1,
        0, 0, 0, 1, 1, 1,
    ])

    return X, y


def test_random_forest_classifier():

    X, y = sample_data()

    model = create_random_forest({
        "n_estimators": 20,
        "max_depth": 4,
    })

    model.fit(X, y)

    probabilities = model.predict_proba(X)[:, 1]

    assert len(probabilities) == len(y)

    assert np.isfinite(
        probabilities
    ).all()


def test_xgboost_classifier():

    X, y = sample_data()

    model = create_xgboost({
        "n_estimators": 20,
        "max_depth": 2,
    })

    model.fit(X, y)

    probabilities = model.predict_proba(X)[:, 1]

    assert len(probabilities) == len(y)

    assert np.isfinite(
        probabilities
    ).all()