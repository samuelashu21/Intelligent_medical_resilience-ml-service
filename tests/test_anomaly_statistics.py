import numpy as np

from app.anomaly.statistical import (
    robust_z_score,
)


def test_robust_z_score():

    values = np.array([
        10,
        10,
        10,
        10,
        100,
    ])

    scores = robust_z_score(
        values,
        median=10,
        mad=0,
    )

    assert np.isfinite(scores).all()


def test_nonzero_mad():

    values = [10, 11, 12, 13, 100]

    scores = robust_z_score(
        values,
        median=12,
        mad=1,
    )

    assert scores[-1] > 3.5