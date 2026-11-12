import joblib
import pandas as pd

from app.stockout.artifacts import (
    load_stockout_registry,
)

from app.stockout.config import (
    ARTIFACT_DIR,
    FEATURE_COLUMNS,
)

from app.stockout.risk import (
    classify_stockout_risk,
    recommend_stockout_action,
)


def load_stockout_model(horizon):

    registry_path = (
        ARTIFACT_DIR / "registry.json"
    )

    registry = load_stockout_registry(
        registry_path
    )

    entry = registry.get(
        str(horizon)
    )

    if entry is None:
        raise FileNotFoundError(
            f"No registered model for {horizon}-day prediction."
        )

    artifact_path = (
        ARTIFACT_DIR / entry["artifact"]
    )

    if not artifact_path.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {artifact_path}"
        )

    return joblib.load(
        artifact_path
    )


def predict_stockout(
    features,
    available_stock,
    daily_demand,
    incoming_quantity=0,
):

    predictions = {}

    for horizon in [7, 14, 30]:

        artifact = load_stockout_model(
            horizon
        )

        model = artifact["model"]

        feature_columns = artifact.get(
            "feature_columns",
            FEATURE_COLUMNS,
        )

        X = pd.DataFrame(
            [features]
        )

        X = X.reindex(
            columns=feature_columns
        ).apply(
            pd.to_numeric,
            errors="coerce",
        ).fillna(-1)

        probability = float(
            model.predict_proba(X)[0, 1]
        )

        predictions[f"{horizon}_days"] = {
            "probability": probability,
            "risk_level": classify_stockout_risk(
                probability
            ),
            "threshold": artifact["threshold"],
            "predicted_stockout": (
                probability >= artifact["threshold"]
            ),
        }

    # Use the highest risk among the three horizons
    # for the overall operational summary.
    overall = max(
        predictions.values(),
        key=lambda item: item["probability"],
    )

    action = recommend_stockout_action(
        risk_level=overall["risk_level"],
        available_stock=available_stock,
        daily_demand=daily_demand,
        incoming_quantity=incoming_quantity,
    )

    return {
        "stockout_risk": predictions,
        "overall_risk": overall["risk_level"],
        "recommended_action": action[
            "recommended_action"
        ],
        "coverage_days": action["coverage_days"],
    }