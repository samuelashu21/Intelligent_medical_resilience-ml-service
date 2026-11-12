import numpy as np


def calculate_mae(y_true, y_pred):

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    return float(
        np.mean(np.abs(y_true - y_pred))
    )


def calculate_rmse(y_true, y_pred):

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    return float(
        np.sqrt(
            np.mean((y_true - y_pred) ** 2)
        )
    )


def calculate_wape(y_true, y_pred):

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    denominator = np.sum(np.abs(y_true))

    if denominator == 0:
        return None

    return float(
        np.sum(np.abs(y_true - y_pred))
        / denominator
        * 100
    )


def calculate_bias(y_true, y_pred):

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    denominator = np.sum(y_true)

    if denominator == 0:
        return None

    return float(
        np.sum(y_pred - y_true)
        / denominator
        * 100
    )


def evaluate_forecast(y_true, y_pred):

    return {
        "mae": calculate_mae(y_true, y_pred),
        "rmse": calculate_rmse(y_true, y_pred),
        "wape": calculate_wape(y_true, y_pred),
        "bias_percent": calculate_bias(
            y_true,
            y_pred,
        ),
    }