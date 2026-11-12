from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

INTERIM_DATA_DIR = PROJECT_ROOT / "data" / "interim"

PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "stockout"

EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "stockout"

HORIZONS = [7, 14, 30]

RANDOM_STATE = 42

TARGET_PREFIX = "stockout_within_"

TARGET_COLUMNS = [
    f"{TARGET_PREFIX}{horizon}d"
    for horizon in HORIZONS
]

GROUP_COLUMNS = [
    "facility_id",
    "medicine_id",
    "unit_code",
]

DATE_COLUMN = "snapshot_date"

FEATURE_COLUMNS = [
    "quantity_on_hand",
    "quantity_reserved",
    "quantity_available",
    "daily_demand",
    "amc",
    "months_of_stock",
    "stockout_days_last_30",
    "stockout_days_last_90",
    "consumption_mean_3m",
    "consumption_mean_6m",
    "consumption_std_3m",
    "consumption_trend_3m",
    "lead_time_days",
    "replenishment_pending",
    "incoming_quantity",
    "days_since_last_receipt",
    "minimum_stock",
    "safety_stock",
    "days_to_expiry",
    "near_expiry_quantity",
    "month",
    "quarter",
    "days_in_month",
    "report_completeness",
]

MODEL_NAMES = [
    "random_forest",
    "xgboost",
]

MINIMUM_TRAINING_ROWS = 50