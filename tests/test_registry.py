import json

import pytest

from app.services.model_registry import ModelRegistry


def test_register_and_retrieve_model(tmp_path):

    registry = ModelRegistry()

    registry.root = tmp_path / "artifacts"
    registry.metadata_root = tmp_path / "metadata"

    registry.root.mkdir()
    registry.metadata_root.mkdir()

    model_file = (
        registry.root / "baseline.joblib"
    )

    model_file.write_bytes(b"test-model-artifact")

    metadata = registry.register_model(
        model_name="forecasting",
        model_version="1.0.0",
        algorithm="baseline",
        artifact_path=str(model_file),
        metrics={
            "mae": 12.5,
        },
        features=[
            "historical_consumption",
        ],
    )

    assert metadata["model_name"] == "forecasting"

    retrieved = registry.get_model_metadata(
        model_name="forecasting",
        model_version="1.0.0",
    )

    assert retrieved["model_version"] == "1.0.0"


def test_registry_rejects_duplicate_version(tmp_path):

    registry = ModelRegistry()

    registry.root = tmp_path / "artifacts"
    registry.metadata_root = tmp_path / "metadata"

    registry.root.mkdir()
    registry.metadata_root.mkdir()

    model_file = registry.root / "model.bin"
    model_file.write_bytes(b"test")

    arguments = {
        "model_name": "forecasting",
        "model_version": "1.0.0",
        "algorithm": "baseline",
        "artifact_path": str(model_file),
    }

    registry.register_model(**arguments)

    with pytest.raises(ValueError):
        registry.register_model(**arguments)


def test_registry_rejects_path_outside_artifact_directory(tmp_path):

    registry = ModelRegistry()

    registry.root = tmp_path / "artifacts"
    registry.metadata_root = tmp_path / "metadata"

    registry.root.mkdir()
    registry.metadata_root.mkdir()

    outside_file = tmp_path / "outside.bin"
    outside_file.write_bytes(b"not allowed")

    with pytest.raises(ValueError):

        registry.register_model(
            model_name="forecasting",
            model_version="1.0.0",
            algorithm="baseline",
            artifact_path=str(outside_file),
        )