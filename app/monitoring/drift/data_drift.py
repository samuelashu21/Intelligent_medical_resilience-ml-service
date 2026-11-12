import numpy as np

from scipy.stats import ks_2samp


def calculate_psi(
    reference,
    current,
    bins=10,
    epsilon=1e-6,
):

    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)

    reference = reference[np.isfinite(reference)]
    current = current[np.isfinite(current)]

    if len(reference) == 0 or len(current) == 0:
        raise ValueError("Both datasets need valid observations.")

    if bins < 2:
        raise ValueError("At least two bins are required.")

    # Derive bin boundaries from the reference population.
    quantiles = np.linspace(0, 1, bins + 1)

    boundaries = np.unique(
        np.quantile(reference, quantiles)
    )

    if len(boundaries) < 2:
        return 0.0

    boundaries[0] = -np.inf
    boundaries[-1] = np.inf

    reference_counts, _ = np.histogram(
        reference,
        bins=boundaries,
    )

    current_counts, _ = np.histogram(
        current,
        bins=boundaries,
    )

    reference_pct = (
        reference_counts + epsilon
    ) / (
        reference_counts.sum()
        + epsilon * len(reference_counts)
    )

    current_pct = (
        current_counts + epsilon
    ) / (
        current_counts.sum()
        + epsilon * len(current_counts)
    )

    psi = np.sum(
        (current_pct - reference_pct)
        * np.log(current_pct / reference_pct)
    )

    return float(psi)


def detect_numerical_drift(
    reference,
    current,
    p_value_threshold=0.05,
    psi_threshold=0.20,
):

    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)

    reference = reference[np.isfinite(reference)]
    current = current[np.isfinite(current)]

    if len(reference) < 2 or len(current) < 2:
        raise ValueError(
            "At least two valid observations are needed per dataset."
        )

    ks_result = ks_2samp(
        reference,
        current,
    )

    psi = calculate_psi(
        reference,
        current,
    )

    drift = (
        ks_result.pvalue < p_value_threshold
        and psi >= psi_threshold
    )

    return {
        "ks_statistic": float(ks_result.statistic),
        "ks_p_value": float(ks_result.pvalue),
        "psi": float(psi),
        "drift_detected": bool(drift),
        "reference_count": int(len(reference)),
        "current_count": int(len(current)),
    }