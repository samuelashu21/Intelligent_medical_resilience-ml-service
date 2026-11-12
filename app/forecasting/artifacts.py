import json

from datetime import datetime, timezone
from pathlib import Path

from app.forecasting.config import (
    EXPERIMENT_DIR,
)


def save_experiment(
    model_name,
    metrics,
    artifact_path,
    dataset_name,
    parameters=None,
):

    EXPERIMENT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    experiment = {
        "model_name": model_name,

        "dataset": dataset_name,

        "parameters": parameters or {},

        "metrics": metrics,

        "artifact_path": str(
            artifact_path
        ),

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    filename = (
        f"{model_name}_"
        f"{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
    )

    output_path = (
        EXPERIMENT_DIR / filename
    )

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            experiment,
            file,
            indent=4,
        )

    return output_path