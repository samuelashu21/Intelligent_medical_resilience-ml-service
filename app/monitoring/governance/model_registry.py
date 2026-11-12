import hashlib
import json

from pathlib import Path
from datetime import datetime, timezone


from app.monitoring.config import ARTIFACT_DIR


REGISTRY_PATH = (
    Path(ARTIFACT_DIR)
    / "model_governance_registry.json"
)


def calculate_file_checksum(path: str) -> str:

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):

            digest.update(chunk)

    return digest.hexdigest()


def load_registry() -> list[dict]:

    if not REGISTRY_PATH.exists():
        return []

    with REGISTRY_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


def register_model(
    *,
    model_name: str,
    model_version: str,
    artifact_path: str,
    training_dataset: str,
    metrics: dict,
    limitations: list[str],
):

    artifact = Path(artifact_path)

    if not artifact.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {artifact_path}"
        )

    registry = load_registry()

    if any(
        item["model_name"] == model_name
        and item["model_version"] == model_version
        for item in registry
    ):
        raise ValueError(
            "This model version is already registered."
        )

    record = {
        "model_name": model_name,
        "model_version": model_version,

        "artifact_path": str(artifact.resolve()),

        "artifact_sha256": calculate_file_checksum(
            str(artifact)
        ),

        "training_dataset": training_dataset,

        "metrics": metrics,

        "limitations": limitations,

        "registered_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "approval_status": "PENDING_REVIEW",

        "deployment_status": "NOT_DEPLOYED",
    }

    registry.append(record)

    REGISTRY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with REGISTRY_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            registry,
            file,
            indent=4,
            allow_nan=False,
        )

    return record