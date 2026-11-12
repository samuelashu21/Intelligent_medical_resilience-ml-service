import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from app.core.config import settings


api_key_header = APIKeyHeader(
    name="X-ML-Service-Key",
    auto_error=False,
)


def verify_ml_service_key(
    supplied_key: str | None = Depends(api_key_header),
):
    if not supplied_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing ML service authentication key.",
        )

    if not secrets.compare_digest(
        supplied_key,
        settings.ml_service_api_key,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid ML service authentication key.",
        )

    return True