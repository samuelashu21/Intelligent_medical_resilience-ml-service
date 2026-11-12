import json

import pandas as pd

from pathlib import Path

from app.monitoring.config import REPORT_DIR

from app.monitoring.drift.monitoring import (
    monitor_features,
)


BASE_DIR = Path(__file__).resolve().parents[1]

REFERENCE_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "monitoring"
    / "reference_features.csv"
)

CURRENT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "monitoring"
    / "current_features.csv"
)


def main():

    if not REFERENCE_PATH.exists():
        raise FileNotFoundError(
            f"Reference dataset not found: {REFERENCE_PATH}"
        )

    if not CURRENT_PATH.exists():
        raise FileNotFoundError(
            f"Current dataset not found: {CURRENT_PATH}"
        )

    reference_df = pd.read_csv(REFERENCE_PATH)
    current_df = pd.read_csv(CURRENT_PATH)

    common_columns = [
        column
        for column in reference_df.columns
        if column in current_df.columns
    ]

    if not common_columns:
        raise ValueError(
            "No common numerical features found."
        )

    reference_features = {}
    current_features = {}

    for column in common_columns:

        if not (
            pd.api.types.is_numeric_dtype(
                reference_df[column]
            )
            and pd.api.types.is_numeric_dtype(
                current_df[column]
            )
        ):
            continue

        reference_features[column] = (
            reference_df[column].dropna().values
        )

        current_features[column] = (
            current_df[column].dropna().values
        )

    if not reference_features:
        raise ValueError(
            "No numerical columns available for drift monitoring."
        )

    results = monitor_features(
        reference_features,
        current_features,
    )

    output = {
        "results": results,
        "drifted_features": [
            result["feature_name"]
            for result in results
            if result.get("drift_detected", False)
        ],
    }

    output_path = (
        Path(REPORT_DIR)
        / "drift_monitoring_results.json"
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            allow_nan=False,
        )

    print(json.dumps(output, indent=4))


if __name__ == "__main__":
    main()