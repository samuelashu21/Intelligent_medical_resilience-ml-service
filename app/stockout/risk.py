def classify_stockout_risk(probability):

    probability = float(probability)

    if not 0 <= probability <= 1:
        raise ValueError(
            "Probability must be between 0 and 1."
        )

    if probability >= 0.80:
        return "CRITICAL"

    if probability >= 0.60:
        return "HIGH"

    if probability >= 0.30:
        return "MEDIUM"

    return "LOW"


def recommend_stockout_action(
    risk_level,
    available_stock,
    daily_demand,
    incoming_quantity=0,
):

    available_stock = max(
        0,
        float(available_stock),
    )

    daily_demand = max(
        0,
        float(daily_demand),
    )

    incoming_quantity = max(
        0,
        float(incoming_quantity),
    )

    if daily_demand > 0:

        coverage_days = (
            available_stock / daily_demand
        )

    else:

        coverage_days = None

    if risk_level == "CRITICAL":

        action = "URGENT_REPLENISHMENT"

    elif risk_level == "HIGH":

        action = "PRIORITIZE_REPLENISHMENT"

    elif risk_level == "MEDIUM":

        action = "MONITOR_AND_REVIEW"

    else:

        action = "ROUTINE_MONITORING"

    if (
        coverage_days is not None
        and coverage_days <= 7
        and incoming_quantity <= 0
    ):

        action = "URGENT_REPLENISHMENT"

    return {
        "risk_level": risk_level,
        "coverage_days": coverage_days,
        "incoming_quantity": incoming_quantity,
        "recommended_action": action,
    }