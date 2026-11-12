from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Minimum remaining shelf life at the time the recipient receives stock.
DEFAULT_MINIMUM_REMAINING_SHELF_LIFE_DAYS = 90

# Donor stock protection.
DEFAULT_DONOR_BUFFER_DAYS = 30

# Recipient planning target.
DEFAULT_TARGET_COVERAGE_DAYS = 60

# Optimization weights.
OPTIMIZATION_WEIGHTS = {
    "recipient_urgency": 1000,
    "clinical_criticality": 500,
    "stockout_risk": 500,
    "quantity_fulfilled": 100,
    "expiry_preference": 10,
    "distance_penalty": 1,
}

# CP-SAT settings.
SOLVER_MAX_TIME_SECONDS = 30
SOLVER_WORKERS = 4
SOLVER_RANDOM_SEED = 42

# A recommendation is not an authorization to move stock.
RECOMMENDATION_STATUS = "PROPOSED"