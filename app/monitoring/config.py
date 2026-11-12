from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = PROJECT_ROOT / "reports" / "monitoring"
ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "monitoring"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "monitoring"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)

# Minimum records for meaningful monitoring.
MINIMUM_EVALUATION_ROWS = 30
MINIMUM_DRIFT_ROWS = 50

# These are initial monitoring thresholds, not validated
# universal thresholds for healthcare supply chains.
DRIFT_P_VALUE_THRESHOLD = 0.05
DRIFT_EFFECT_SIZE_THRESHOLD = 0.20

# Operational alert thresholds.
MAX_FORECAST_WAPE = 0.30
MIN_STOCKOUT_RECALL = 0.70
MAX_STOCKOUT_BRIER_SCORE = 0.20

# These thresholds must be calibrated using historical
# validation results and operational review capacity.
MAX_ANOMALY_REVIEW_RATE = 0.10

MONITORING_VERSION = "1.0.0"