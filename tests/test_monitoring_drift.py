import numpy as np
import pytest

from app.monitoring.drift.data_drift import (
    calculate_psi,
    detect_numerical_drift,
)


def test_psi_is_nonnegative():

    reference = np.random.default_rng(42).normal(
        100, 10, 500
    )

    current = np.random.default_rng(43).normal(
        100, 10, 500
    )

    result = calculate_psi(
        reference,
        current,
    )

    assert result >= 0


def test_detect_distribution_change():

    reference = np.random.default_rng(42).normal(
        100, 10, 500
    )

    current = np.random.default_rng(43).normal(
        150, 10, 500
    )

    result = detect_numerical_drift(
        reference,
        current,
    )

    assert result["drift_detected"] is True


def test_insufficient_drift_data_rejected():

    with pytest.raises(ValueError):
        detect_numerical_drift(
            [1],
            [2],
        )