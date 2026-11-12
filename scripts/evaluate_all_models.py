import json
import math
from pathlib import Path

from app.monitoring.evaluation.forecasting import (
    evaluate_forecast,
)
from app.monitoring.evaluation.stockout import (
    evaluate_stockout_predictions,
)
from app.monitoring.evaluation.anomaly import (
    evaluate_unlabeled_anomalies,
)
from app.monitoring.evaluation.risk import (
    evaluate_risk_ranking,
)
from app.monitoring.evaluation.redistribution import (
    evaluate_redistribution,
)
from app.monitoring.config import (
    EXPERIMENT_DIR,
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_PATH = (
    Path(EXPERIMENT_DIR)
    / "phase38_evaluation_summary.json"
)


def sanitize_json(value):
    if isinstance(value, dict):
        return {
            key: sanitize_json(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            sanitize_json(item)
            for item in value
        ]

    if isinstance(value, float) and not math.isfinite(value):
        return None

    return value


def load_csv(path):
    if not path.exists():
        return None

    return pd.read_csv(path)


def evaluate_forecasting():
    path = (
        BASE_DIR
        / "experiments"
        / "forecasting"
        / "forecast_test_predictions.csv"
    )

    df = load_csv(path)

    if df is None:
        return {
            "status": "SKIPPED",
            "reason": "Forecast test predictions file not found.",
        }

    required = {"actual", "predicted"}

    if not required.issubset(df.columns):
        raise ValueError(
            f"Forecast evaluation requires columns: {required}"
        )

    return evaluate_forecast(
        df["actual"],
        df["predicted"],
    )


def evaluate_stockout():
    path = (
        BASE_DIR
        / "experiments"
        / "stockout"
        / "stockout_test_predictions.csv"
    )

    df = load_csv(path)

    if df is None:
        return {
            "status": "SKIPPED",
            "reason": "Stockout test predictions file not found.",
        }

    required = {"actual", "probability"}

    if not required.issubset(df.columns):
        raise ValueError(
            f"Stockout evaluation requires columns: {required}"
        )

    threshold = (
        float(df["threshold"].iloc[0])
        if "threshold" in df.columns
        else 0.5
    )

    return evaluate_stockout_predictions(
        df["actual"],
        df["probability"],
        threshold,
    )


def evaluate_anomaly():
    path = (
        BASE_DIR
        / "experiments"
        / "anomaly"
        / "anomaly_test_results.csv"
    )

    df = load_csv(path)

    if df is None:
        return {
            "status": "SKIPPED",
            "reason": "Anomaly test results file not found.",
        }

    required = {"decision_score", "is_ml_anomaly"}

    if not required.issubset(df.columns):
        raise ValueError(
            f"Anomaly evaluation requires columns: {required}"
        )

    return evaluate_unlabeled_anomalies(
        anomaly_scores=df["decision_score"],
        predicted_labels=df["is_ml_anomaly"],
    )


def evaluate_risk():
    path = (
        BASE_DIR
        / "experiments"
        / "risk"
        / "risk_test_predictions.csv"
    )

    df = load_csv(path)

    if df is None:
        return {
            "status": "SKIPPED",
            "reason": "Risk test predictions file not found.",
        }

    required = {"actual_stockout", "risk_score"}

    if not required.issubset(df.columns):
        raise ValueError(
            f"Risk evaluation requires columns: {required}"
        )

    return evaluate_risk_ranking(
        df["actual_stockout"],
        df["risk_score"],
        k=min(50, len(df)),
    )


def evaluate_redistribution_from_results():
    path = (
        BASE_DIR
        / "experiments"
        / "redistribution"
        / "redistribution_evaluation.json"
    )

    if not path.exists():
        return {
            "status": "SKIPPED",
            "reason": "Redistribution evaluation data not found.",
        }

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        values = json.load(file)

    return evaluate_redistribution(**values)


def main():
    results = {
        "forecasting": evaluate_forecasting(),
        "stockout": evaluate_stockout(),
        "anomaly": evaluate_anomaly(),
        "risk": evaluate_risk(),
        "redistribution": (
            evaluate_redistribution_from_results()
        ),
    }

    report = {
        "phase": 38,
        "evaluation_status": "COMPLETED_WITH_AVAILABLE_DATA",
        "results": results,
    }

    report = sanitize_json(report)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
            allow_nan=False,
        )

    print(json.dumps(report, indent=4))

    print(
        f"\nEvaluation report saved to: {OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()