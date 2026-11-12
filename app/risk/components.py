from app.risk.schemas import RiskObservation


def clamp(value: float, minimum: float = 0, maximum: float = 100) -> float:
    return max(minimum, min(maximum, value))


def calculate_stockout_risk(obs: RiskObservation) -> float:
    """
    Prioritize near-term stockout risk.

    The 7-day probability receives the greatest weight because
    imminent stockouts require faster intervention.
    """
    score = (
        0.50 * obs.stockout_probability_7d
        + 0.30 * obs.stockout_probability_14d
        + 0.20 * obs.stockout_probability_30d
    )

    return clamp(score * 100)


def calculate_demand_risk(obs: RiskObservation) -> float:
    """
    Compare forecast demand with historical demand.
    Also account for demand variability.
    """
    historical = obs.historical_daily_demand
    forecast = obs.forecast_daily_demand

    if historical <= 0:
        growth_risk = 100 if forecast > 0 else 0
    else:
        demand_ratio = forecast / historical

        # No additional growth risk when demand is stable or declining.
        growth_risk = clamp(
            ((demand_ratio - 1.0) / 1.0) * 100
        )

    if forecast > 0:
        variability_ratio = obs.demand_std / forecast
        variability_risk = clamp(variability_ratio * 100)
    else:
        variability_risk = 0

    return clamp(
        0.70 * growth_risk
        + 0.30 * variability_risk
    )


def calculate_inventory_risk(obs: RiskObservation) -> float:
    """
    Evaluate available stock against daily demand and safety stock.
    """
    available = (
        obs.quantity_on_hand
        - obs.quantity_reserved
    )

    if available < 0:
        return 100

    demand = max(
        obs.forecast_daily_demand,
        obs.daily_consumption,
    )

    if demand <= 0:
        return 0 if available > obs.safety_stock else 50

    days_of_stock = available / demand

    if days_of_stock <= 0:
        coverage_risk = 100
    elif days_of_stock <= 7:
        coverage_risk = 95
    elif days_of_stock <= 14:
        coverage_risk = 80
    elif days_of_stock <= 30:
        coverage_risk = 60
    elif days_of_stock <= 60:
        coverage_risk = 30
    else:
        coverage_risk = 5

    if available < obs.safety_stock:
        coverage_risk = max(coverage_risk, 75)

    return clamp(coverage_risk)


def calculate_criticality_risk(obs: RiskObservation) -> float:
    """
    Clinical criticality and essential-medicine status.
    """
    score = obs.criticality_score

    if obs.is_essential_medicine:
        score = max(score, 75)

    return clamp(score)


def calculate_facility_risk(obs: RiskObservation) -> float:
    """
    Importance of the facility to the healthcare network.

    The importance score should be assigned by an authorized
    health-system policy, not inferred from population alone.
    """
    return clamp(obs.facility_importance_score)


def calculate_supplier_risk(obs: RiskObservation) -> float:
    """
    Low supplier reliability and delivery delays increase risk.
    """
    reliability_risk = 100 - obs.supplier_reliability_score

    delay_risk = clamp(
        (obs.supplier_delay_days / 30) * 100
    )

    return clamp(
        0.65 * reliability_risk
        + 0.35 * delay_risk
    )


def calculate_lead_time_risk(obs: RiskObservation) -> float:
    """
    Compare replenishment lead time with stock coverage.
    """
    available = (
        obs.quantity_on_hand
        - obs.quantity_reserved
    )

    demand = max(
        obs.forecast_daily_demand,
        obs.daily_consumption,
    )

    if demand <= 0:
        return clamp(
            (obs.lead_time_days / 60) * 100
        )

    days_of_stock = available / demand

    if obs.lead_time_days <= 0:
        return 0

    if days_of_stock <= obs.lead_time_days:
        return 100

    remaining_buffer = days_of_stock - obs.lead_time_days

    if remaining_buffer >= 60:
        return 5

    return clamp(
        100 - (remaining_buffer / 60) * 95
    )


def calculate_all_components(obs: RiskObservation) -> dict:
    return {
        "stockout": calculate_stockout_risk(obs),
        "demand": calculate_demand_risk(obs),
        "inventory": calculate_inventory_risk(obs),
        "criticality": calculate_criticality_risk(obs),
        "facility": calculate_facility_risk(obs),
        "supplier": calculate_supplier_risk(obs),
        "lead_time": calculate_lead_time_risk(obs),
    }