"""Конфигурация из .env через Pydantic."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки сервиса."""

    app_name: str = "Code Quality Assessor"
    debug: bool = False
    log_level: str = "INFO"

    model_config = {"env_file": ".env"}


settings = Settings()
