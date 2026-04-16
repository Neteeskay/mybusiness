from functools import lru_cache

from pydantic import AnyHttpUrl, Field, TypeAdapter, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "People Voting Platform"
    VERSION: str = "0.1.0"
    API_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "local"
    ENABLE_DOCS: bool = True

    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "voting"
    POSTGRES_USER: str = "voting"
    POSTGRES_PASSWORD: str = "voting"
    DATABASE_URL: str | None = None

    REDIS_URL: str = "redis://redis:6379/0"

    JWT_SECRET_KEY: str = Field(default="change-me-in-production", min_length=16)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    CORS_ORIGINS: str = "http://localhost:3000"
    ADMIN_PHONE: str = ""
    PUBLIC_BASE_URL: str = "http://localhost:8000"
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_BYTES: int = 5 * 1024 * 1024

    RATE_LIMIT_WINDOW_SECONDS: int = 60
    RATE_LIMIT_MAX_REQUESTS: int = 120
    VOTE_RATE_LIMIT_PER_MINUTE: int = 10
    VOTE_IP_DAILY_LIMIT: int = 500
    VOTE_DEVICE_DAILY_LIMIT: int = 500
    MASS_IP_UNIQUE_USERS_LIMIT: int = 20
    CAPTCHA_TTL_SECONDS: int = 300

    AUTH_WINDOW_SECONDS: int = 600
    AUTH_REQUEST_LIMIT: int = 5
    AUTH_VERIFY_LIMIT: int = 10

    NEW_USER_FREE_VOTES: int = 1
    NEW_USER_BONUS_VOTES: int = 0
    DAILY_FREE_VOTES: int = 1
    DAILY_FREE_VOTE_TIMEZONE: str = "Europe/Moscow"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            "postgresql+asyncpg://"
            f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @field_validator("CORS_ORIGINS")
    @classmethod
    def validate_cors_origins(cls, value: str) -> str:
        adapter = TypeAdapter(AnyHttpUrl)
        for origin in [item.strip() for item in value.split(",") if item.strip()]:
            adapter.validate_python(origin)
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
