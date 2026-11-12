from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import configure_logging

from app.api.routes import (
    health,
    forecasting,
    stockout,
    anomaly,
    models,
)
from app.stockout.router import router as stockout_router
from app.anomaly.router import router as anomaly_router
from app.risk.router import router as risk_router
from app.redistribution.router import (
    router as redistribution_router,
)
from app.monitoring.router import (
    router as monitoring_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    configure_logging()

    settings.artifact_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    settings.metadata_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI and machine learning services for "
        "medicine supply-chain resilience."
    ),
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)


app.include_router(
    health.router,
)

app.include_router(
    forecasting.router,
    prefix=settings.ml_api_prefix,
)

app.include_router(
    stockout.router,
    prefix=settings.ml_api_prefix,
)

app.include_router(
    anomaly.router,
    prefix=settings.ml_api_prefix,
)

app.include_router(
    models.router,
    prefix=settings.ml_api_prefix,
)

app.include_router(
    stockout_router,
)
app.include_router(
    anomaly_router
)

app.include_router(risk_router)
app.include_router(redistribution_router)
app.include_router(monitoring_router)

@app.get("/")
def root():

    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "documentation": (
            "/docs" if settings.debug else None
        ),
    }