import pandas as pd
import numpy as np


def validate_required_columns(df, required_columns):
    missing = sorted(
        set(required_columns) - set(df.columns)
    )

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )


def validate_nonnegative(df, columns):
    errors = {}

    for column in columns:

        if column not in df.columns:
            continue

        values = pd.to_numeric(
            df[column],
            errors="coerce",
        )

        errors[column] = int(
            (values < 0).sum()
        )

    return errors


def count_missing_values(df):
    return {
        column: int(count)
        for column, count in
        df.isna().sum().items()
    }


def count_duplicate_keys(df, keys):
    return int(
        df.duplicated(
            subset=keys,
            keep=False,
        ).sum()
    )


def check_numeric_finiteness(df, columns):
    result = {}

    for column in columns:

        if column not in df.columns:
            continue

        values = pd.to_numeric(
            df[column],
            errors="coerce",
        )

        result[column] = int(
            (~np.isfinite(values.dropna())).sum()
        )

    return result


def build_quality_report(df, dataset_name, key_columns, numeric_columns):
    report = {
        "dataset": dataset_name,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_values": count_missing_values(df),
        "duplicate_key_rows": count_duplicate_keys(
            df,
            key_columns,
        ),
        "negative_values": validate_nonnegative(
            df,
            numeric_columns,
        ),
        "non_finite_values": check_numeric_finiteness(
            df,
            numeric_columns,
        ),
    }

    report["duplicate_key_rows"] = int(
        report["duplicate_key_rows"]
    )

    return report