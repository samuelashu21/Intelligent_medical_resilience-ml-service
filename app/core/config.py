from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Intelligent_medical_resilience AI ML Service"

    app_version: str = "1.0.0"

    app_env: str = "development"

    debug: bool = True

    ml_api_prefix: str = "/api/v1"

    ml_service_api_key: str = Field(
        min_length=32,
    )

    django_backend_url: str = "http://127.0.0.1:8000"

    model_artifact_dir: str = "artifacts"

    model_metadata_dir: str = "artifacts/metadata"

    log_level: str = "INFO"

    log_file: str = "logs/ml-service.log"

    default_forecast_horizon: int = Field(
        default=30,
        ge=1,
        le=365,
    )

    max_forecast_horizon: int = Field(
        default=365,
        ge=1,
        le=365,
    )

    max_batch_size: int = Field(
        default=1000,
        ge=1,
        le=10000,
    )

    time_zone: str = "Africa/Addis_Ababa"

    @property
    def artifact_path(self) -> Path:
        return BASE_DIR / self.model_artifact_dir

    @property
    def metadata_path(self) -> Path:
        return BASE_DIR / self.model_metadata_dir

    @property
    def log_path(self) -> Path:
        return BASE_DIR / self.log_file


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()