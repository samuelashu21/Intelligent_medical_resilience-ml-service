import pandas as pd

from app.anomaly.scoring import (
    classify_anomaly_severity,
)

def test_normal_observation():

    row = {
        "is_ml_anomaly": False,
        "rule_negative_inventory": False,
        "rule_reserved_exceeds_stock": False,
        "rule_large_negative_adjustment": False,
        "rule_unusual_receipt": False,
        "rule_reporting_delay": False,
        "rule_long_lead_time": False,
        "rule_consumption_spike": False,
        "rule_consumption_drop": False,
    }

    assert classify_anomaly_severity(
        row
    ) == "NORMAL"


def test_negative_inventory_is_critical():

    row = {
        "is_ml_anomaly": False,
        "rule_negative_inventory": True,
    }

    assert classify_anomaly_severity(
        row
    ) == "CRITICAL"