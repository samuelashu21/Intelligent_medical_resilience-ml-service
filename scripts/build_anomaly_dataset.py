from app.anomaly.config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
)

from app.anomaly.dataset import (
    load_anomaly_dataset,
    validate_anomaly_dataset,
)

from app.anomaly.features import (
    engineer_anomaly_features,
)

from app.anomaly.rules import (
    apply_anomaly_rules,
)

from app.anomaly.statistical import (
    detect_statistical_anomalies,
)


def main():

    input_path = (
        RAW_DATA_DIR
        / "anomaly_observations.csv"
    )

    df = load_anomaly_dataset(
        input_path
    )

    validate_anomaly_dataset(
        df
    )

    df = engineer_anomaly_features(
        df
    )

    df = detect_statistical_anomalies(
        df,
        columns=[
            "consumed_quantity",
            "adjustment_quantity",
            "received_quantity",
        ],
    )

    df = apply_anomaly_rules(
        df
    )

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        PROCESSED_DATA_DIR
        / "anomaly_features.csv"
    )

    df.to_csv(
        output_path,
        index=False,
    )

    print(
        "Anomaly dataset saved:",
        output_path,
    )

    print(
        "\nNumber of records:",
        len(df),
    )

    print(
        "\nRule-based anomaly counts:"
    )

    rule_columns = [
        column
        for column in df.columns
        if column.startswith("rule_")
    ]

    print(
        df[rule_columns].sum()
    )


if __name__ == "__main__":
    main()