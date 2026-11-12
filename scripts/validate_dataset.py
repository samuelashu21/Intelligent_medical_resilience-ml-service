import json

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "processed"

REPORT_DIR = ROOT / "data" / "reports"


def main():

    path = DATA_DIR / "monthly_features.csv"

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    df = pd.read_csv(path)

    errors = []

    required = [
        "facility_id",
        "medicine_id",
        "unit_code",
        "period",
        "estimated_demand",
        "stockout_days",
        "stockout_target",
    ]

    for column in required:

        if column not in df.columns:
            errors.append(
                f"Missing column: {column}"
            )

    if errors:
        raise ValueError("\n".join(errors))

    df["period"] = pd.to_datetime(
        df["period"],
        errors="coerce",
    )

    if df["period"].isna().any():
        errors.append(
            "Invalid period values found."
        )

    if (df["estimated_demand"].dropna() < 0).any():
        errors.append(
            "Negative estimated demand found."
        )

    if not df["stockout_target"].dropna().isin([0, 1]).all():
        errors.append(
            "Stockout target contains values outside 0 and 1."
        )

    duplicate_count = int(
        df.duplicated(
            subset=[
                "facility_id",
                "medicine_id",
                "unit_code",
                "period",
            ]
        ).sum()
    )

    if duplicate_count:
        errors.append(
            f"{duplicate_count} duplicate series-period rows."
        )

    report = {
        "rows": len(df),
        "facilities": int(
            df["facility_id"].nunique()
        ),
        "medicines": int(
            df["medicine_id"].nunique()
        ),
        "units": sorted(
            df["unit_code"].dropna().unique().tolist()
        ),
        "missing_targets": int(
            df["estimated_demand"].isna().sum()
        ),
        "duplicate_rows": duplicate_count,
        "errors": errors,
    }

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    (
        REPORT_DIR / "validation_report.json"
    ).write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=4))

    if errors:
        raise SystemExit(
            "Dataset validation failed."
        )

    print("Dataset validation passed.")


if __name__ == "__main__":
    main()