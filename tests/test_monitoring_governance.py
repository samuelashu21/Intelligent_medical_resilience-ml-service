import pytest

from app.monitoring.governance.model_card import (
    create_model_card,
)


def test_model_card_creation():

    card = create_model_card(
        model_name="stockout_predictor",
        model_version="1.0.0",
        purpose="Predict stockout risk.",
        training_data="Historical inventory",
        evaluation_data="Chronological test data",
        metrics={"recall": 0.8},
        intended_use=["Early warning"],
        limitations=["Requires complete inventory data"],
        human_oversight="Pharmacist review",
    )

    assert card["model_name"] == "stockout_predictor"
    assert card["model_version"] == "1.0.0"
    assert card["deployment_status"] == "NOT_APPROVED"
    assert len(card["limitations"]) > 0