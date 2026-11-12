import numpy as np
import pandas as pd

from app.stockout.config import (
    GROUP_COLUMNS,
    DATE_COLUMN,
    HORIZONS,
)


def create_future_stockout_labels(
    df,
    horizon_days=30,
):

    df = df.copy()

    df[DATE_COLUMN] = pd.to_datetime(
        df[DATE_COLUMN]
    )

    df = df.sort_values(
        GROUP_COLUMNS + [DATE_COLUMN]
    )

    results = []

    for _, group in df.groupby(GROUP_COLUMNS):

        group = group.copy().reset_index(
            drop=True
        )

        dates = group[DATE_COLUMN].to_numpy()

        available = group[
            "quantity_available"
        ].to_numpy(dtype=float)

        for horizon in HORIZONS:

            labels = []

            for index, current_date in enumerate(dates):

                future_date = (
                    pd.Timestamp(current_date)
                    + pd.Timedelta(days=horizon)
                )

                future_indices = np.where(
                    (
                        dates > current_date
                    )
                    &
                    (
                        dates <= future_date
                    )
                )[0]

                if len(future_indices) == 0:

                    labels.append(np.nan)
                    continue

                last_future_date = pd.Timestamp(
                    dates[future_indices[-1]]
                )

                if last_future_date < future_date:

                    labels.append(np.nan)
                    continue

                future_values = available[
                    future_indices
                ]

                if np.isnan(future_values).any():

                    labels.append(np.nan)
                    continue

                stockout = (
                    future_values <= 0
                ).any()

                labels.append(
                    int(stockout)
                )

            group[
                f"stockout_within_{horizon}d"
            ] = labels

        results.append(group)

    return pd.concat(
        results,
        ignore_index=True,
    )