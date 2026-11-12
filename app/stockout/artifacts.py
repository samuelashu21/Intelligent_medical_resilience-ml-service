import json

from pathlib import Path


def save_stockout_registry(
    registry_path,
    models,
):

    registry_path = Path(registry_path)

    registry_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        registry_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            models,
            file,
            indent=4,
        )


def load_stockout_registry(registry_path):

    registry_path = Path(registry_path)

    with open(
        registry_path,
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)