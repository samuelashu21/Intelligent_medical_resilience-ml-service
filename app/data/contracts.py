DAILY_CONSUMPTION_COLUMNS = [
    "facility_id",
    "medicine_id",
    "date",
    "quantity",
    "unit_code",
    "stockout_days",
]

MONTHLY_REPORT_COLUMNS = [
    "facility_id",
    "medicine_id",
    "year",
    "month",
    "opening_stock",
    "received_quantity",
    "consumed_quantity",
    "losses_quantity",
    "closing_stock",
    "stockout_days",
    "unit_code",
    "status",
]

INVENTORY_SNAPSHOT_COLUMNS = [
    "facility_id",
    "medicine_id",
    "date",
    "quantity_on_hand",
    "quantity_reserved",
    "quantity_expired",
    "unit_code",
]

REQUIRED_DAILY_COLUMNS = [
    "facility_id",
    "medicine_id",
    "date",
    "quantity",
    "unit_code",
]

REQUIRED_MONTHLY_COLUMNS = [
    "facility_id",
    "medicine_id",
    "year",
    "month",
    "consumed_quantity",
    "unit_code",
]