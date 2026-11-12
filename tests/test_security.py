from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings


client = TestClient(app)


def test_forecasting_requires_authentication():

    response = client.post(
        "/api/v1/forecasting/predict",
        json={},
    )

    assert response.status_code == 401


def test_forecasting_rejects_invalid_key():

    response = client.post(
        "/api/v1/forecasting/predict",
        headers={
            "X-ML-Service-Key": "incorrect-key",
        },
        json={},
    )

    assert response.status_code == 403


def test_forecasting_accepts_service_key():

    response = client.post(
        "/api/v1/forecasting/predict",
        headers={
            "X-ML-Service-Key": settings.ml_service_api_key,
        },
        json={},
    )

    # Authentication succeeds; empty payload fails validation.
    assert response.status_code == 422