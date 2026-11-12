import json

from datetime import datetime, timezone
from pathlib import Path


from app.monitoring.config import REPORT_DIR


def generate_monitoring_report(
    model_results,
    drift_results,
    filename=None,
):

    warnings = []

    failed_models = []

    for result in model_results:

        if result.get("status") in {
            "FAILED",
            "DEGRADED",
        }:
            failed_models.append(result["model_name"])

    drifted_features = [
        item["feature_name"]
        for item in drift_results
        if item.get("drift_detected", False)
    ]

    insufficient_features = [
        item["feature_name"]
        for item in drift_results
        if item.get("status") == "INSUFFICIENT_DATA"
    ]

    if failed_models:
        warnings.append(
            "Models requiring attention: "
            + ", ".join(failed_models)
        )

    if drifted_features:
        warnings.append(
            "Drift detected in: "
            + ", ".join(drifted_features)
        )

    if insufficient_features:
        warnings.append(
            "Insufficient monitoring data for: "
            + ", ".join(insufficient_features)
        )

    if failed_models:
        overall_status = "DEGRADED"
    elif drifted_features:
        overall_status = "REVIEW_REQUIRED"
    elif insufficient_features:
        overall_status = "INSUFFICIENT_DATA"
    else:
        overall_status = "HEALTHY"

    report = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "overall_status": overall_status,

        "model_results": model_results,

        "drift_results": drift_results,

        "warnings": warnings,
    }

    if filename is None:
        filename = (
            "monitoring_"
            + datetime.now(timezone.utc).strftime(
                "%Y%m%d_%H%M%S"
            )
            + ".json"
        )

    path = Path(REPORT_DIR) / filename

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            allow_nan=False,
        )

    return report