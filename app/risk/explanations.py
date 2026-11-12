from app.risk.schemas import RiskObservation


def generate_risk_reasons(
    obs: RiskObservation,
    components: dict,
) -> list[str]:

    reasons = []

    if obs.stockout_probability_7d >= 0.70:
        reasons.append(
            "High predicted stockout probability within 7 days."
        )

    elif obs.stockout_probability_14d >= 0.70:
        reasons.append(
            "High predicted stockout probability within 14 days."
        )

    elif obs.stockout_probability_30d >= 0.70:
        reasons.append(
            "High predicted stockout probability within 30 days."
        )

    if components["inventory"] >= 80:
        reasons.append(
            "Available inventory is critically low relative to demand."
        )

    elif components["inventory"] >= 60:
        reasons.append(
            "Inventory coverage is below the desired operating level."
        )

    if components["demand"] >= 60:
        reasons.append(
            "Forecast demand is increasing or unusually variable."
        )

    if components["criticality"] >= 75:
        reasons.append(
            "Medicine has high clinical or essential-medicine criticality."
        )

    if components["facility"] >= 75:
        reasons.append(
            "Facility has high strategic or service-delivery importance."
        )

    if components["supplier"] >= 60:
        reasons.append(
            "Supplier reliability or recent delivery delays increase risk."
        )

    if components["lead_time"] >= 70:
        reasons.append(
            "Available stock may not cover the expected replenishment lead time."
        )

    if obs.anomaly_detected:
        reasons.append(
            "Phase 35 detected an operational anomaly requiring investigation."
        )

    if obs.quantity_reserved > obs.quantity_on_hand:
        reasons.append(
            "Reserved quantity exceeds on-hand inventory."
        )

    if not reasons:
        reasons.append(
            "No major risk signal was detected by the current scoring rules."
        )

    return reasons


def generate_recommended_actions(
    obs: RiskObservation,
    category: str,
    components: dict,
) -> list[str]:

    actions = []

    if category == "CRITICAL":
        actions.append(
            "Escalate to the responsible district or regional supply-chain team."
        )

    if components["inventory"] >= 60:
        actions.append(
            "Verify physical stock and review replenishment requirements."
        )

    if components["stockout"] >= 60:
        actions.append(
            "Review urgent replenishment or inter-facility redistribution options."
        )

    if components["supplier"] >= 60:
        actions.append(
            "Review alternative approved suppliers and outstanding purchase orders."
        )

    if components["lead_time"] >= 70:
        actions.append(
            "Consider an alternative supply route or emergency redistribution."
        )

    if obs.anomaly_detected:
        actions.append(
            "Request an authorized pharmacist to investigate the detected anomaly."
        )

    if obs.data_completeness < 0.80:
        actions.append(
            "Verify missing or incomplete inventory and consumption reports."
        )

    if not actions:
        actions.append(
            "Continue routine inventory monitoring and scheduled replenishment."
        )

    return actions