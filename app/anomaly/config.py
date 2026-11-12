from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "anomaly"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "anomaly"

RANDOM_STATE = 42

GROUP_COLUMNS = [
    "facility_id",
    "medicine_id",
    "unit_code",
]

DATE_COLUMN = "observation_date"

REQUIRED_COLUMNS = [
    "facility_id",
    "medicine_id",
    "unit_code",
    "observation_date",
    "quantity_on_hand",
    "quantity_reserved",
    "consumed_quantity",
    "received_quantity",
    "adjustment_quantity",
    "lead_time_days",
]

ANOMALY_FEATURES = [
    "quantity_on_hand",
    "quantity_reserved",
    "quantity_available",
    "consumed_quantity",
    "received_quantity",
    "adjustment_quantity",
    "daily_consumption",
    "consumption_median_3m",
    "consumption_mad_3m",
    "consumption_ratio",
    "receipt_ratio",
    "adjustment_ratio",
    "lead_time_days",
    "days_since_last_receipt",
    "months_of_stock",
    "stockout_days",
    "reporting_gap_days",
]

CONTAMINATION = 0.03

MINIMUM_TRAINING_ROWS = 100

RISK_THRESHOLDS = {
    "LOW": 0.30,
    "MEDIUM": 0.55,
    "HIGH": 0.75,
    "CRITICAL": 0.90,
}

RULE_SEVERITY = {
    "rule_negative_inventory": "CRITICAL",
    "rule_reserved_exceeds_stock": "CRITICAL",
    "rule_large_negative_adjustment": "HIGH",
    "rule_unusual_receipt": "MEDIUM",
    "rule_reporting_delay": "MEDIUM",
    "rule_long_lead_time": "MEDIUM",
    "rule_consumption_spike": "HIGH",
    "rule_consumption_drop": "MEDIUM",
}