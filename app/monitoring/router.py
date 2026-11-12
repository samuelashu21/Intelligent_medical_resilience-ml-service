import json

from fastapi import APIRouter, HTTPException

from pathlib import Path

from app.monitoring.config import REPORT_DIR


router = APIRouter(
    prefix="/api/v1/monitoring",
    tags=["AI Model Monitoring"],
)


@router.get("/latest")
def get_latest_monitoring_report():

    reports = list(
        Path(REPORT_DIR).glob("monitoring_*.json")
    )

    if not reports:
        raise HTTPException(
            status_code=404,
            detail="No monitoring report is available.",
        )

    latest = max(
        reports,
        key=lambda path: path.stat().st_mtime,
    )

    with latest.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


@router.get("/drift")
def get_drift_report():

    path = (
        Path(REPORT_DIR)
        / "drift_monitoring_results.json"
    )

    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="No drift report is available.",
        )

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)