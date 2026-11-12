import json

from datetime import datetime, timezone
from pathlib import Path

from app.monitoring.config import ARTIFACT_DIR


AUDIT_PATH = (
    Path(ARTIFACT_DIR)
    / "model_audit_events.jsonl"
)


def record_model_event(
    *,
    model_name,
    model_version,
    event_type,
    actor,
    details=None,
):

    event = {
        "model_name": model_name,
        "model_version": model_version,

        "event_type": event_type,

        "actor": actor,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "details": details or {},
    }

    AUDIT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with AUDIT_PATH.open(
        "a",
        encoding="utf-8",
    ) as file:

        file.write(
            json.dumps(event, allow_nan=False)
            + "\n"
        )

    return event