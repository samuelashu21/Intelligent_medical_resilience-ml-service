from datetime import datetime, timezone


def create_model_card(
    *,
    model_name,
    model_version,
    purpose,
    training_data,
    evaluation_data,
    metrics,
    intended_use,
    limitations,
    human_oversight,
):

    return {
        "model_name": model_name,
        "model_version": model_version,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "purpose": purpose,

        "training_data": training_data,

        "evaluation_data": evaluation_data,

        "evaluation_metrics": metrics,

        "intended_use": intended_use,

        "limitations": limitations,

        "human_oversight": human_oversight,

        "deployment_status": "NOT_APPROVED",
    }