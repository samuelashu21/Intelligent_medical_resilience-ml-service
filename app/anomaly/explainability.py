def explain_anomaly(row):

    reasons = []

    if row.get("rule_negative_inventory", False):

        reasons.append(
            "Inventory balance is negative."
        )

    if row.get("rule_reserved_exceeds_stock", False):

        reasons.append(
            "Reserved stock exceeds available on-hand stock."
        )

    if row.get("rule_large_negative_adjustment", False):

        reasons.append(
            "Large negative inventory adjustment detected."
        )

    if row.get("rule_unusual_receipt", False):

        reasons.append(
            "Received quantity is unusually large relative to the stock balance."
        )

    if row.get("rule_reporting_delay", False):

        reasons.append(
            "Facility reporting interval is unusually long."
        )

    if row.get("rule_long_lead_time", False):

        reasons.append(
            "Supplier delivery lead time exceeds the configured threshold."
        )

    if row.get("rule_consumption_spike", False):

        reasons.append(
            "Consumption is substantially above the historical median."
        )

    if row.get("rule_consumption_drop", False):

        reasons.append(
            "Consumption is substantially below the historical median."
        )

    if row.get("consumed_quantity_robust_z_anomaly", False):

        reasons.append(
            "Consumption differs significantly from its robust historical reference."
        )

    if row.get("is_ml_anomaly", False):

        reasons.append(
            "Isolation Forest identified an unusual multivariate pattern."
        )

    return reasons


def classify_anomaly_category(row):

    if (
        row.get("rule_negative_inventory", False)
        or row.get("rule_reserved_exceeds_stock", False)
        or row.get("rule_large_negative_adjustment", False)
    ):

        return "INVENTORY_INTEGRITY"

    if (
        row.get("rule_consumption_spike", False)
        or row.get("rule_consumption_drop", False)
    ):

        return "CONSUMPTION"

    if (
        row.get("rule_long_lead_time", False)
        or row.get("rule_unusual_receipt", False)
    ):

        return "SUPPLY_CHAIN"

    if row.get("rule_reporting_delay", False):

        return "REPORTING"

    if row.get("is_ml_anomaly", False):

        return "MULTIVARIATE"

    return "NORMAL"