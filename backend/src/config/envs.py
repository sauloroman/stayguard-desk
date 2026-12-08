"""Environment configuration adapter (equivalent to BiblioCloud envs.adapter.ts)."""

from __future__ import annotations

from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent


class Envs(BaseSettings):
    """Typed environment settings loaded from backend/.env."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PORT: int = Field(default=8000, ge=1, le=65535)
    APP_ENV: str = Field(default="development")
    MONGO_DB_NAME: str = Field(default="stayguard_db")
    MONGODB_URI: str = Field(default="")
    CORS_ORIGINS: str = Field(default="http://localhost:5173")
    MODEL_ARTIFACTS_DIR: str = Field(default="artifacts")
    RANDOM_STATE: int = Field(default=42)

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def artifacts_path(self) -> Path:
        raw_path = Path(self.MODEL_ARTIFACTS_DIR)
        return raw_path if raw_path.is_absolute() else BACKEND_ROOT / raw_path

    @property
    def docs_path(self) -> Path:
        return PROJECT_ROOT / "docs"

    def require_mongo_uri(self) -> str:
        if not self.MONGODB_URI.strip():
            raise ValueError(
                "MONGODB_URI is required in backend/.env to connect to MongoDB Atlas."
            )
        return self.MONGODB_URI.strip()


envs = Envs()
