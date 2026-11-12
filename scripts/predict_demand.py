import argparse
import json

import joblib
import pandas as pd

from app.forecasting.config import (
    ARTIFACT_DIR,
    PROCESSED_DATA_DIR,
    GROUP_COLUMNS,
    DATE_COLUMN,
)

from app.forecasting.forecasting import (
    forecast_facility_medicine,
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--facility-id",
        required=True,
    )

    parser.add_argument(
        "--medicine-id",
        required=True,
    )

    parser.add_argument(
        "--unit-code",
        required=True,
    )

    parser.add_argument(
        "--model",
        default="xgboost",
    )

    parser.add_argument(
        "--horizon",
        type=int,
        default=3,
    )

    args = parser.parse_args()

    history_path = (
        PROCESSED_DATA_DIR
        / "monthly_features.csv"
    )

    history_df = pd.read_csv(
        history_path
    )

    history_df[DATE_COLUMN] = pd.to_datetime(
        history_df[DATE_COLUMN]
    )

    selected = history_df[
        (
            history_df["facility_id"].astype(str)
            == str(args.facility_id)
        )
        &
        (
            history_df["medicine_id"].astype(str)
            == str(args.medicine_id)
        )
        &
        (
            history_df["unit_code"].astype(str)
            == str(args.unit_code)
        )
    ].copy()

    if selected.empty:
        raise ValueError(
            "No historical data found for this facility and medicine."
        )

    artifact_path = (
        ARTIFACT_DIR
        / f"{args.model}_v1.joblib"
    )

    model = joblib.load(
        artifact_path
    )

    predictions = forecast_facility_medicine(
        model=model,
        history=selected,
        horizon=args.horizon,
    )

    print(
        json.dumps(
            predictions,
            indent=4,
        )
    )


if __name__ == "__main__":
    main()