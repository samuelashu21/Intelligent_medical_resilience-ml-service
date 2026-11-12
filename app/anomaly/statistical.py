import numpy as np
import pandas as pd


def robust_z_score(
    values,
    median,
    mad,
):

    values = np.asarray(
        values,
        dtype=float,
    )

    if mad is None or not np.isfinite(mad) or mad == 0:

        return np.zeros_like(values)

    return (
        0.6745 * (values - median)
    ) / mad


def detect_statistical_anomalies(
    df,
    columns,
    threshold=3.5,
):

    result = df.copy()

    for column in columns:

        values = pd.to_numeric(
            result[column],
            errors="coerce",
        )

        valid = values.dropna()

        if len(valid) < 10:

            result[f"{column}_robust_z"] = np.nan

            result[f"{column}_anomaly"] = False

            continue

        median = valid.median()

        mad = (
            valid - median
        ).abs().median()

        scores = robust_z_score(
            values.fillna(np.nan).to_numpy(),
            median,
            mad,
        )

        result[
            f"{column}_robust_z"
        ] = scores

        result[
            f"{column}_anomaly"
        ] = (
            np.abs(scores) >= threshold
        )

    return result