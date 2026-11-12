import pandas as pd


def detect_inventory_rules(df):

    result = df.copy()

    result["rule_negative_inventory"] = (
        result["quantity_on_hand"] < 0
    )

    result["rule_reserved_exceeds_stock"] = (
        result["quantity_reserved"]
        > result["quantity_on_hand"]
    )

    result["rule_large_negative_adjustment"] = (
        result["adjustment_quantity"]
        < -(
            result["quantity_on_hand"].abs()
            * 0.20
        )
    )

    result["rule_unusual_receipt"] = (
        result["received_quantity"]
        > (
            result["quantity_on_hand"].abs()
            * 2
        )
    )

    result["rule_reporting_delay"] = (
        result["reporting_gap_days"] > 30
    )

    result["rule_long_lead_time"] = (
        result["lead_time_days"] > 60
    )

    return result


def detect_consumption_rules(df):

    result = df.copy()

    baseline = result[
        "consumption_median_3m"
    ]

    result["rule_consumption_spike"] = (
        (
            result["consumed_quantity"]
            > baseline * 3
        )
        &
        baseline.notna()
        &
        (baseline > 0)
    )

    result["rule_consumption_drop"] = (
        (
            result["consumed_quantity"]
            < baseline * 0.20
        )
        &
        baseline.notna()
        &
        (baseline > 0)
    )

    return result


def apply_anomaly_rules(df):

    result = detect_inventory_rules(df)

    result = detect_consumption_rules(
        result
    )

    return result