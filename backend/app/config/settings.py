from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "BusPy Enterprise Portal"
    portal_version: str = "0.1.0"
    architecture_version: str = "1.3.0"
    architecture_status: str = "FROZEN"
    api_prefix: str = "/api/v1"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:5173"]
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="BUSPY_PORTAL_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
