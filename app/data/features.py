import pandas as pd
import numpy as np


SERIES_KEYS = [
    "facility_id",
    "medicine_id",
    "unit_code",
]


def validate_identifiers(df):
    required = SERIES_KEYS + ["date", "quantity"]

    missing = [
        column
        for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df[SERIES_KEYS].isna().any().any():
        raise ValueError(
            "Facility, medicine and unit identifiers cannot be null."
        )

    if df["date"].isna().any():
        raise ValueError(
            "Invalid or missing dates found."
        )

    if df["quantity"].isna().any():
        raise ValueError(
            "Missing consumption quantities found."
        )

    if (df["quantity"] < 0).any():
        raise ValueError(
            "Negative consumption quantities found."
        )


def aggregate_daily_consumption(df):
    df = df.copy()

    validate_identifiers(df)

    # A duplicate date may represent multiple valid
    # transactions. Sum only after validating that
    # they share the same facility, medicine and unit.
    grouped = (
        df.groupby(
            SERIES_KEYS + ["date"],
            as_index=False,
        )
        .agg(
            quantity=("quantity", "sum"),
            stockout_days=(
                "stockout_days",
                "max",
            ),
        )
    )

    return grouped.sort_values(
        SERIES_KEYS + ["date"]
    ).reset_index(drop=True)


def aggregate_monthly_reports(df):
    df = df.copy()

    df["period"] = pd.to_datetime(
        dict(
            year=df["year"],
            month=df["month"],
            day=1,
        ),
        errors="coerce",
    )

    if df["period"].isna().any():
        raise ValueError(
            "Invalid monthly reporting period."
        )

    # Only approved reports are used in the
    # initial supervised training dataset.
    df = df[
        df["status"].eq("APPROVED")
    ].copy()

    duplicate_mask = df.duplicated(
        subset=SERIES_KEYS + ["period"],
        keep=False,
    )

    if duplicate_mask.any():
        duplicate_rows = df.loc[
            duplicate_mask,
            SERIES_KEYS + ["period"],
        ]

        raise ValueError(
            "Duplicate approved monthly reports detected. "
            f"Inspect these rows:\n{duplicate_rows.head(20)}"
        )

    if df.empty:
        return df

    return df.sort_values(
        SERIES_KEYS + ["period"]
    ).reset_index(drop=True)


def build_monthly_panel(monthly_df):
    """
    Build a continuous monthly panel for each
    facility-medicine-unit combination.

    Missing months remain NaN until their reporting
    status is verified.
    """

    if monthly_df.empty:
        return pd.DataFrame()

    records = []

    for key, group in monthly_df.groupby(
        SERIES_KEYS,
        dropna=False,
    ):

        group = group.sort_values("period")

        first_period = group["period"].min()
        last_period = group["period"].max()

        full_periods = pd.date_range(
            first_period,
            last_period,
            freq="MS",
        )

        indexed = (
            group.set_index("period")
            .reindex(full_periods)
        )

        indexed.index.name = "period"

        indexed = indexed.reset_index()

        indexed["facility_id"] = key[0]
        indexed["medicine_id"] = key[1]
        indexed["unit_code"] = key[2]

        indexed["report_present"] = (
            indexed["status"].notna()
        )

        indexed["report_approved"] = (
            indexed["status"].eq("APPROVED")
        )

        # Missing reports are NOT converted to zero.
        indexed["consumption_observed"] = (
            indexed["consumed_quantity"].notna()
        )

        records.append(indexed)

    panel = pd.concat(
        records,
        ignore_index=True,
    )

    return panel.sort_values(
        SERIES_KEYS + ["period"]
    ).reset_index(drop=True)


def estimate_stockout_censored_demand(
    panel,
    window_months=3,
):
    panel = panel.copy()

    panel["estimated_demand"] = (
        panel["consumed_quantity"]
    )

    panel["demand_estimation_method"] = (
        "OBSERVED"
    )

    panel["demand_estimated"] = False

    panel["expected_daily_demand"] = np.nan

    panel["estimated_unmet_demand"] = 0.0

    for _, indices in panel.groupby(
        SERIES_KEYS,
        dropna=False,
    ).groups.items():

        group = panel.loc[indices].sort_values(
            "period"
        )

        for row_index, row in group.iterrows():

            stockout_days = row.get(
                "stockout_days",
                np.nan,
            )

            observed = row.get(
                "consumed_quantity",
                np.nan,
            )

            if pd.isna(observed):
                continue

            if pd.isna(stockout_days):
                continue

            stockout_days = int(stockout_days)

            days_in_month = int(
                row["period"].days_in_month
            )

            if not 0 <= stockout_days <= days_in_month:
                continue

            if stockout_days == 0:
                continue

            historical = group[
                (group["period"] < row["period"])
                & (group["stockout_days"].fillna(0) == 0)
                & group["consumed_quantity"].notna()
            ].tail(window_months)

            if historical.empty:
                panel.loc[
                    row_index,
                    "demand_estimation_method",
                ] = "INSUFFICIENT_HISTORY"

                continue

            daily_rates = (
                historical["consumed_quantity"]
                / historical["period"].dt.days_in_month
            )

            expected_daily = float(
                daily_rates.median()
            )

            estimated_unmet = (
                expected_daily * stockout_days
            )

            estimated_total = (
                float(observed) + estimated_unmet
            )

            panel.loc[
                row_index,
                "expected_daily_demand",
            ] = expected_daily

            panel.loc[
                row_index,
                "estimated_unmet_demand",
            ] = estimated_unmet

            panel.loc[
                row_index,
                "estimated_demand",
            ] = estimated_total

            panel.loc[
                row_index,
                "demand_estimation_method",
            ] = "RECENT_NON_STOCKOUT_MEDIAN"

            panel.loc[
                row_index,
                "demand_estimated",
            ] = True

    return panel


def create_monthly_features(panel):
    df = panel.copy()

    df = df.sort_values(
        SERIES_KEYS + ["period"]
    ).reset_index(drop=True)

    df["year"] = df["period"].dt.year

    df["month"] = df["period"].dt.month

    df["quarter"] = df["period"].dt.quarter

    df["days_in_month"] = (
        df["period"].dt.days_in_month
    )

    df["month_sin"] = np.sin(
        2 * np.pi * df["month"] / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * df["month"] / 12
    )

    # Historical target features use the prior period.
    grouped = df.groupby(
        SERIES_KEYS,
        sort=False,
    )

    for lag in [1, 2, 3, 6, 12]:

        df[f"consumption_lag_{lag}"] = (
            grouped["estimated_demand"]
            .shift(lag)
        )

    shifted = grouped[
        "estimated_demand"
    ].shift(1)

    df["rolling_mean_3"] = (
        shifted.groupby(
            [
                df["facility_id"],
                df["medicine_id"],
                df["unit_code"],
            ]
        )
        .rolling(3, min_periods=2)
        .mean()
        .reset_index(level=[0, 1, 2], drop=True)
    )

    df["rolling_std_3"] = (
        shifted.groupby(
            [
                df["facility_id"],
                df["medicine_id"],
                df["unit_code"],
            ]
        )
        .rolling(3, min_periods=2)
        .std()
        .reset_index(level=[0, 1, 2], drop=True)
    )

    df["stockout_days_previous_month"] = (
        grouped["stockout_days"].shift(1)
    )

    df["report_present_previous_month"] = (
        grouped["report_present"].shift(1)
    )

    return df


def create_stockout_labels(panel):
    df = panel.copy()

    df["stockout_target"] = np.nan

    known = df["stockout_days"].notna()

    df.loc[
        known & (df["stockout_days"] > 0),
        "stockout_target",
    ] = 1

    df.loc[
        known & (df["stockout_days"] == 0),
        "stockout_target",
    ] = 0

    return df