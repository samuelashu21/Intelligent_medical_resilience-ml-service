from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RISK_WEIGHTS = {
    "stockout": 0.30,
    "demand": 0.15,
    "inventory": 0.15,
    "criticality": 0.15,
    "facility": 0.10,
    "supplier": 0.10,
    "lead_time": 0.05,
}

RISK_THRESHOLDS = {
    "CRITICAL": 80,
    "HIGH": 60,
    "MEDIUM": 40,
    "LOW": 0,
}

# Operational overrides.
CRITICALITY_OVERRIDE = 90

# Initial policy values; calibrate with domain experts.
DEFAULT_MINIMUM_STOCK_DAYS = 30
DEFAULT_HIGH_LEAD_TIME_DAYS = 60

# The score is an index, not a probability.
RISK_SCORE_VERSION = "1.0.0"