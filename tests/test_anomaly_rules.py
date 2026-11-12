import pandas as pd

from app.anomaly.rules import (
    apply_anomaly_rules,
)


def test_negative_inventory_rule():

    df = pd.DataFrame({
        "quantity_on_hand": [-5],
        "quantity_reserved": [0],
        "adjustment_quantity": [-10],
        "received_quantity": [0],
        "consumed_quantity": [0],
        "consumption_median_3m": [10],
        "reporting_gap_days": [1],
        "lead_time_days": [14],
    })

    result = apply_anomaly_rules(df)

    assert result.iloc[0][
        "rule_negative_inventory"
    ]


def test_consumption_spike_rule():

    df = pd.DataFrame({
        "quantity_on_hand": [100],
        "quantity_reserved": [0],
        "adjustment_quantity": [0],
        "received_quantity": [0],
        "consumed_quantity": [100],
        "consumption_median_3m": [10],
        "reporting_gap_days": [1],
        "lead_time_days": [14],
    })

    result = apply_anomaly_rules(df)

    assert result.iloc[0][
        "rule_consumption_spike"
    ]