"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ==========================================================================
    # APPLICATION
    # ==========================================================================
    app_name: str = Field(default="aula-ai", description="Application name")
    app_env: str = Field(default="development", description="Environment")
    debug: bool = Field(default=False, description="Debug mode")
    secret_key: str = Field(..., min_length=32, description="Secret key for encryption")

    # ==========================================================================
    # DATABASE
    # ==========================================================================
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="aula_db")
    postgres_user: str = Field(default="aula_user")
    postgres_password: str = Field(default="aula_secret")

    @property
    def database_url(self) -> str:
        """Build async database URL."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def database_url_sync(self) -> str:
        """Build sync database URL for Alembic."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # ==========================================================================
    # REDIS
    # ==========================================================================
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_password: str = Field(default="")
    redis_db: int = Field(default=0)
    redis_cache_db: int = Field(default=1)
    redis_celery_db: int = Field(default=2)

    @property
    def redis_url(self) -> str:
        """Build Redis URL for sessions."""
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def redis_cache_url(self) -> str:
        """Build Redis URL for cache."""
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_cache_db}"

    @property
    def celery_broker_url(self) -> str:
        """Build Celery broker URL."""
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_celery_db}"

    # ==========================================================================
    # JWT AUTHENTICATION
    # ==========================================================================
    jwt_secret_key: str = Field(..., min_length=32)
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=30)
    jwt_refresh_token_expire_days: int = Field(default=7)

    # ==========================================================================
    # COOKIE SECURITY
    # ==========================================================================
    cookie_secure: bool = Field(default=True, description="Use Secure flag for cookies (HTTPS only)")
    cookie_samesite: str = Field(default="lax", description="SameSite cookie policy: strict, lax, or none")
    cookie_domain: str | None = Field(default=None, description="Cookie domain (None for current domain)")

    @property
    def cookie_secure_flag(self) -> bool:
        """Return False for development, True for production."""
        return self.app_env != "development"

    # ==========================================================================
    # LLM PROVIDERS
    # ==========================================================================
    openai_api_key: str | None = Field(default=None)
    openai_model: str = Field(default="gpt-4o")
    anthropic_api_key: str | None = Field(default=None)
    anthropic_model: str = Field(default="claude-sonnet-4-20250514")
    gemini_api_key: str | None = Field(default=None)
    gemini_model: str = Field(default="gemini-2.0-flash")
    default_llm_provider: str = Field(default="gemini")

    @field_validator("default_llm_provider")
    @classmethod
    def validate_llm_provider(cls, v: str) -> str:
        allowed = ["openai", "anthropic", "gemini"]
        if v not in allowed:
            raise ValueError(f"LLM provider must be one of {allowed}")
        return v

    # ==========================================================================
    # N8N INTEGRATION
    # ==========================================================================
    n8n_webhook_base_url: str | None = Field(default=None)
    n8n_api_key: str | None = Field(default=None)
    n8n_webhook_secret: str | None = Field(default=None, description="Secret for validating n8n webhook callbacks")
    n8n_workflow_generate_content: str | None = Field(default=None)
    n8n_workflow_generate_questions: str | None = Field(default=None)
    n8n_workflow_build_moodle: str | None = Field(default=None)

    # ==========================================================================
    # GOOGLE DRIVE
    # ==========================================================================
    google_service_account_file: str | None = Field(default=None)
    google_drive_root_folder_id: str | None = Field(default=None)

    # ==========================================================================
    # MOODLE
    # ==========================================================================
    moodle_base_url: str | None = Field(default=None)
    moodle_ws_token: str | None = Field(default=None)

    # ==========================================================================
    # EMAIL (SMTP)
    # ==========================================================================
    smtp_host: str = Field(default="smtp.gmail.com")
    smtp_port: int = Field(default=587)
    smtp_user: str | None = Field(default=None)
    smtp_password: str | None = Field(default=None)
    smtp_from_email: str = Field(default="noreply@aula-ai.com")
    smtp_from_name: str = Field(default="Aula AI")
    smtp_tls: bool = Field(default=True)

    # ==========================================================================
    # FRONTEND
    # ==========================================================================
    frontend_url: str = Field(default="http://localhost:3000")

    # ==========================================================================
    # CORS
    # ==========================================================================
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"]
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v

    # ==========================================================================
    # RATE LIMITING
    # ==========================================================================
    rate_limit_per_minute: int = Field(default=60)

    # ==========================================================================
    # PAGINATION
    # ==========================================================================
    default_page_size: int = Field(default=20)
    max_page_size: int = Field(default=100)

    # ==========================================================================
    # FILE STORAGE (criterios2)
    # ==========================================================================
    file_storage_path: str = Field(
        default="./storage",
        description="Base path for file storage (theory, exercises, MCQ, video scripts)"
    )

    @property
    def FILE_STORAGE_PATH(self) -> str:
        """Alias for file_storage_path for backwards compatibility."""
        return self.file_storage_path


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()