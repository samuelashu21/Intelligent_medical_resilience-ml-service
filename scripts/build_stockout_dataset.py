import pandas as pd

from app.stockout.dataset import (
    load_stockout_dataset,
)

from app.stockout.features import (
    engineer_stockout_features,
)

from app.stockout.labels import (
    create_future_stockout_labels,
)

from app.stockout.config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
)


def main():

    input_path = (
        RAW_DATA_DIR
        / "inventory_snapshots.csv"
    )

    df = load_stockout_dataset(
        input_path
    )

    df = engineer_stockout_features(
        df
    )

    df = create_future_stockout_labels(
        df
    )

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        PROCESSED_DATA_DIR
        / "stockout_labeled.csv"
    )

    df.to_csv(
        output_path,
        index=False,
    )

    print(
        "Stockout dataset saved:",
        output_path,
    )

    print("\nLabel distribution:")

    for horizon in [7, 14, 30]:

        column = f"stockout_within_{horizon}d"

        print(
            f"\n{horizon}-day target:"
        )

        print(
            df[column].value_counts(
                dropna=False
            )
        )


if __name__ == "__main__":
    main()