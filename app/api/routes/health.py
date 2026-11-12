from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings


router = APIRouter(
    tags=["Health"],
)


@router.get("/health")
def health_check():

    return {
        "success": True,
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "status": "healthy",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
    }


@router.get("/ready")
def readiness_check():

    settings.artifact_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    settings.metadata_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    return {
        "success": True,
        "status": "ready",
        "artifact_directory_available": (
            settings.artifact_path.exists()
        ),
        "metadata_directory_available": (
            settings.metadata_path.exists()
        ),
    }