from pathlib import Path

from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent
_ENV_FILE = PROJECT_ROOT / ".env"
PROJECT_NAME = "Сервисы региона"


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "region_services"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    ADMIN_HOST: str = "0.0.0.0"
    ADMIN_PORT: int = 8080

    SESSION_SECRET: str = "change-me-session-secret"
    ADMIN_LOGIN: str = "admin"
    ADMIN_PASSWORD: str = "admin"

    LOG_LEVEL: str = "INFO"

    model_config = {"env_file": _ENV_FILE, "env_file_encoding": "utf-8"}

    @staticmethod
    def _public_host(bind_host: str) -> str:
        return "localhost" if bind_host in ("0.0.0.0", "::") else bind_host

    @property
    def miniapp_public_url(self) -> str:
        return f"http://{self._public_host(self.API_HOST)}:{self.API_PORT}"

    @property
    def admin_public_url(self) -> str:
        return f"http://{self._public_host(self.ADMIN_HOST)}:{self.ADMIN_PORT}"


settings = Settings()
