from app.risk.schemas import RiskObservation


def validate_observation(observation: RiskObservation) -> None:
    if not observation.facility_id.strip():
        raise ValueError("facility_id cannot be empty.")

    if not observation.medicine_id.strip():
        raise ValueError("medicine_id cannot be empty.")

    if observation.quantity_reserved > (
        observation.quantity_on_hand + observation.incoming_quantity
    ):
        # This is not rejected because it may represent an existing
        # inventory-integrity issue. It will affect inventory risk.
        pass

    if observation.anomaly_severity not in {
        "NORMAL",
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL",
    }:
        raise ValueError("Invalid anomaly severity.")

    if observation.supplier_reliability_score > 100:
        raise ValueError("Supplier reliability must not exceed 100.")

    if observation.criticality_score > 100:
        raise ValueError("Criticality must not exceed 100.")