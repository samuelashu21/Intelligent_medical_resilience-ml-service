from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "forecasting"

EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "forecasting"

DEMAND_DATASET = PROCESSED_DATA_DIR / "demand_train.csv"

FEATURE_COLUMNS = [
    "year",
    "month",
    "quarter",
    "days_in_month",
    "month_sin",
    "month_cos",
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_6",
    "lag_12",
    "rolling_mean_3",
    "rolling_std_3",
    "previous_stockout_days",
    "report_completeness",
]

TARGET_COLUMN = "estimated_demand"

GROUP_COLUMNS = [
    "facility_id",
    "medicine_id",
    "unit_code",
]

DATE_COLUMN = "period"

RANDOM_STATE = 42

MINIMUM_TRAINING_ROWS = 30

FORECAST_HORIZONS = [1, 3, 6]

MODEL_NAMES = [
    "seasonal_naive",
    "moving_average",
    "random_forest",
    "xgboost",
]