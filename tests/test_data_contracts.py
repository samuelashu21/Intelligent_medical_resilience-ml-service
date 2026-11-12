import pytest

from app.data.quality import validate_required_columns


def test_required_columns_pass():

    columns = [
        "facility_id",
        "medicine_id",
        "date",
        "quantity",
        "unit_code",
    ]

    validate_required_columns(
        columns_to_frame(columns),
        columns,
    )


def columns_to_frame(columns):

    import pandas as pd

    return pd.DataFrame(
        columns=columns
    )


def test_missing_column_fails():

    import pandas as pd

    df = pd.DataFrame(
        columns=[
            "facility_id",
            "medicine_id",
        ]
    )

    with pytest.raises(ValueError):
        validate_required_columns(
            df,
            [
                "facility_id",
                "medicine_id",
                "quantity",
            ],
        )