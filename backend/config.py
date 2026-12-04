from pathlib import Path

from pydantic_settings import BaseSettings

_ROOT = Path(__file__).resolve().parent
_ENV_FILE = _ROOT / ".env"
PROJECT_ROOT = _ROOT.parent
PROJECT_NAME = "Сервисы региона"


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "region_services"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    LOG_LEVEL: str = "INFO"

    model_config = {"env_file": _ENV_FILE, "env_file_encoding": "utf-8"}


settings = Settings()
