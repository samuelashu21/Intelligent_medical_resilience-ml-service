import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from app.data.preprocessing import (
    load_monthly_reports,
)

from app.data.features import (
    aggregate_monthly_reports,
    build_monthly_panel,
    estimate_stockout_censored_demand,
    create_monthly_features,
    create_stockout_labels,
)

from app.data.quality import (
    build_quality_report,
)

from app.data.splitting import (
    chronological_split,
)


ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"

INTERIM_DIR = ROOT / "data" / "interim"

PROCESSED_DIR = ROOT / "data" / "processed"

REPORT_DIR = ROOT / "data" / "reports"

MANIFEST_DIR = ROOT / "data" / "manifests"


for directory in [
    INTERIM_DIR,
    PROCESSED_DIR,
    REPORT_DIR,
    MANIFEST_DIR,
]:
    directory.mkdir(
        parents=True,
        exist_ok=True,
    )


def calculate_sha256(path):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def save_json(data, path):

    path.write_text(
        json.dumps(
            data,
            indent=4,
            default=str,
        ),
        encoding="utf-8",
    )


def main():

    source_path = (
        RAW_DIR / "monthly_reports.csv"
    )

    monthly = load_monthly_reports(
        source_path
    )

    if monthly.empty:
        raise ValueError(
            "No approved monthly consumption reports were found."
        )

    monthly = aggregate_monthly_reports(
        monthly
    )

    monthly_quality = build_quality_report(
        monthly,
        dataset_name="approved_monthly_reports",
        key_columns=[
            "facility_id",
            "medicine_id",
            "unit_code",
            "year",
            "month",
        ],
        numeric_columns=[
            "opening_stock",
            "received_quantity",
            "consumed_quantity",
            "losses_quantity",
            "closing_stock",
            "stockout_days",
        ],
    )

    panel = build_monthly_panel(
        monthly
    )

    panel = estimate_stockout_censored_demand(
        panel
    )

    features = create_monthly_features(
        panel
    )

    features = create_stockout_labels(
        features
    )

    # Only rows with an observed or explicitly
    # estimated target can be used for demand training.
    demand_dataset = features[
        features["estimated_demand"].notna()
    ].copy()

    # Keep missing labels out of classification training.
    stockout_dataset = features[
        features["stockout_target"].notna()
    ].copy()

    if demand_dataset.empty:
        raise ValueError(
            "No valid demand training observations are available."
        )

    demand_splits = chronological_split(
        demand_dataset,
        date_column="period",
    )

    for split_name in [
        "train",
        "validation",
        "test",
    ]:

        demand_splits[split_name].to_csv(
            PROCESSED_DIR
            / f"demand_{split_name}.csv",
            index=False,
        )

    if len(stockout_dataset["period"].unique()) >= 3:

        stockout_splits = chronological_split(
            stockout_dataset,
            date_column="period",
        )

        for split_name in [
            "train",
            "validation",
            "test",
        ]:

            stockout_splits[split_name].to_csv(
                PROCESSED_DIR
                / f"stockout_{split_name}.csv",
                index=False,
            )

    demand_quality = build_quality_report(
        demand_dataset,
        dataset_name="demand_features",
        key_columns=[
            "facility_id",
            "medicine_id",
            "unit_code",
            "period",
        ],
        numeric_columns=[
            "estimated_demand",
            "consumed_quantity",
            "stockout_days",
            "rolling_mean_3",
            "rolling_std_3",
        ],
    )

    features.to_csv(
        INTERIM_DIR / "monthly_panel.csv",
        index=False,
    )

    features.to_csv(
        PROCESSED_DIR / "monthly_features.csv",
        index=False,
    )

    report = {
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "source_file": str(source_path.name),
        "source_sha256": calculate_sha256(
            source_path
        ),
        "monthly_report_quality": monthly_quality,
        "demand_dataset_quality": demand_quality,
        "total_panel_rows": len(features),
        "demand_training_rows": len(demand_dataset),
        "stockout_labeled_rows": len(stockout_dataset),
        "unique_facilities": int(
            features["facility_id"].nunique()
        ),
        "unique_medicines": int(
            features["medicine_id"].nunique()
        ),
        "split_dates": demand_splits["split_dates"],
        "demand_estimation_methods": (
            features["demand_estimation_method"]
            .value_counts(dropna=False)
            .to_dict()
        ),
    }

    save_json(
        report,
        REPORT_DIR / "dataset_quality_report.json",
    )

    manifest = {
        "dataset_name": "mediresilience_monthly_demand",
        "dataset_version": "1.0.0",
        "created_at": report["created_at"],
        "source_sha256": report["source_sha256"],
        "target": "estimated_demand",
        "time_column": "period",
        "group_columns": [
            "facility_id",
            "medicine_id",
            "unit_code",
        ],
        "split_strategy": "chronological",
        "demand_estimation": (
            "recent non-stockout monthly median"
        ),
        "feature_file": "monthly_features.csv",
        "training_file": "demand_train.csv",
        "validation_file": "demand_validation.csv",
        "test_file": "demand_test.csv",
    }

    save_json(
        manifest,
        MANIFEST_DIR / "dataset_manifest.json",
    )

    print("\nDATASET PREPARATION COMPLETE")

    print(
        json.dumps(
            report,
            indent=4,
            default=str,
        )
    )


if __name__ == "__main__":
    main()