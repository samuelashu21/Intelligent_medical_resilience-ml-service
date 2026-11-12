import numpy as np
import pandas as pd

from app.anomaly.models import (
    create_isolation_forest,
)


def test_isolation_forest_training():

    rng = np.random.default_rng(42)

    X = pd.DataFrame({
        "consumption": rng.normal(
            10,
            2,
            200,
        ),
        "inventory": rng.normal(
            100,
            20,
            200,
        ),
    })

    model = create_isolation_forest(
        contamination=0.05
    )

    model.fit(X)

    predictions = model.predict(X)

    assert len(predictions) == 200

    assert set(
        predictions
    ).issubset({-1, 1})


def test_isolation_forest_scores():

    X = pd.DataFrame({
        "consumption": [10, 12, 11, 1000],
        "inventory": [100, 110, 105, 5],
    })

    model = create_isolation_forest(
        contamination=0.25
    )

    model.fit(X)

    scores = model.decision_function(X)

    assert np.isfinite(scores).all()