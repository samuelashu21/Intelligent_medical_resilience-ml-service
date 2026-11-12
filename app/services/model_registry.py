import json
import re

from pathlib import Path
from datetime import datetime, timezone
from typing import Any

from app.core.config import settings


MODEL_NAME_PATTERN = re.compile(
    r"^[a-zA-Z0-9_-]{1,80}$"
)

VERSION_PATTERN = re.compile(
    r"^[a-zA-Z0-9._-]{1,80}$"
)


class ModelRegistry:

    def __init__(self):

        self.root = settings.artifact_path

        self.metadata_root = settings.metadata_path

        self.root.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.metadata_root.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _validate_name(self, name: str):

        if not MODEL_NAME_PATTERN.fullmatch(name):
            raise ValueError("Invalid model name.")

    def _validate_version(self, version: str):

        if not VERSION_PATTERN.fullmatch(version):
            raise ValueError("Invalid model version.")

    def register_model(
        self,
        *,
        model_name: str,
        model_version: str,
        algorithm: str,
        artifact_path: str,
        metrics: dict[str, float] | None = None,
        features: list[str] | None = None,
    ) -> dict[str, Any]:

        self._validate_name(model_name)
        self._validate_version(model_version)

        artifact = Path(artifact_path).resolve()

        if not artifact.is_relative_to(self.root.resolve()):
            raise ValueError(
                "Model artifact must be inside the artifact directory."
            )

        if not artifact.exists() or not artifact.is_file():
            raise FileNotFoundError(
                "Model artifact does not exist."
            )

        metadata = {
            "model_name": model_name,
            "model_version": model_version,
            "algorithm": algorithm,
            "artifact_path": str(artifact.relative_to(self.root.resolve())),
            "metrics": metrics or {},
            "features": features or [],
            "registered_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "is_active": False,
        }

        metadata_file = (
            self.metadata_root
            / f"{model_name}_{model_version}.json"
        )

        if metadata_file.exists():
            raise ValueError(
                "This model version is already registered."
            )

        metadata_file.write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8",
        )

        return metadata

    def get_model_metadata(
        self,
        *,
        model_name: str,
        model_version: str,
    ) -> dict[str, Any]:

        self._validate_name(model_name)
        self._validate_version(model_version)

        metadata_file = (
            self.metadata_root
            / f"{model_name}_{model_version}.json"
        )

        if not metadata_file.exists():
            raise FileNotFoundError(
                "Model version is not registered."
            )

        metadata = json.loads(
            metadata_file.read_text(
                encoding="utf-8"
            )
        )

        return metadata

    def list_models(self) -> list[dict[str, Any]]:

        results = []

        for metadata_file in sorted(
            self.metadata_root.glob("*.json")
        ):

            results.append(
                json.loads(
                    metadata_file.read_text(
                        encoding="utf-8"
                    )
                )
            )

        return results


model_registry = ModelRegistry()