import pandas as pd
import pytest

from app.data.features import (
    aggregate_monthly_reports,
    build_monthly_panel,
    estimate_stockout_censored_demand,
    create_monthly_features,
    create_stockout_labels,
)


def sample_monthly_data():

    return pd.DataFrame({
        "facility_id": ["F1", "F1", "F1", "F1"],
        "medicine_id": ["M1", "M1", "M1", "M1"],
        "unit_code": ["TABLET", "TABLET", "TABLET", "TABLET"],
        "year": [2026, 2026, 2026, 2026],
        "month": [1, 2, 3, 4],
        "opening_stock": [500, 400, 300, 200],
        "received_quantity": [0, 0, 0, 0],
        "consumed_quantity": [100, 80, 90, 70],
        "losses_quantity": [0, 0, 0, 0],
        "closing_stock": [400, 320, 210, 140],
        "stockout_days": [0, 5, 0, 0],
        "status": ["APPROVED"] * 4,
    })


def test_aggregate_monthly_reports():

    df = aggregate_monthly_reports(
        sample_monthly_data()
    )

    assert len(df) == 4


def test_duplicate_monthly_reports_rejected():

    df = sample_monthly_data()

    df = pd.concat(
        [df, df.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError):
        aggregate_monthly_reports(df)


def test_monthly_panel_preserves_missing_month():

    df = sample_monthly_data()

    df = df[df["month"] != 2]

    panel = build_monthly_panel(
        aggregate_monthly_reports(df)
    )

    assert len(panel) == 3
    assert panel["report_present"].all()


def test_monthly_panel_marks_missing_period():

    df = sample_monthly_data()

    df = df[df["month"] != 2]

    panel = build_monthly_panel(
        aggregate_monthly_reports(df)
    )

    missing_month = panel[
        panel["period"].dt.month == 2
    ]

    assert len(missing_month) == 1

    assert not missing_month.iloc[0]["report_present"]

    assert pd.isna(
        missing_month.iloc[0]["consumed_quantity"]
    )


def test_stockout_correction_retains_observed_consumption():

    df = sample_monthly_data()

    panel = build_monthly_panel(
        aggregate_monthly_reports(df)
    )

    corrected = estimate_stockout_censored_demand(
        panel
    )

    february = corrected[
        corrected["period"].dt.month == 2
    ].iloc[0]

    assert february["consumed_quantity"] == 80

    assert february["estimated_demand"] >= 80

    assert february["demand_estimated"]


def test_lag_features_do_not_use_current_target():

    df = sample_monthly_data()

    panel = build_monthly_panel(
        aggregate_monthly_reports(df)
    )

    panel = estimate_stockout_censored_demand(
        panel
    )

    features = create_monthly_features(
        panel
    )

    march = features[
        features["period"].dt.month == 3
    ].iloc[0]

    assert march["consumption_lag_1"] == (
        features[
            features["period"].dt.month == 2
        ].iloc[0]["estimated_demand"]
    )


def test_stockout_labels():

    df = sample_monthly_data()

    panel = build_monthly_panel(
        aggregate_monthly_reports(df)
    )

    labels = create_stockout_labels(panel)

    february = labels[
        labels["period"].dt.month == 2
    ].iloc[0]

    january = labels[
        labels["period"].dt.month == 1
    ].iloc[0]

    assert february["stockout_target"] == 1
    assert january["stockout_target"] == 0