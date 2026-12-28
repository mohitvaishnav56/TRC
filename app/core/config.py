from enum import Enum
from typing import Any
from urllib.parse import urlparse

from pydantic import (
    Field,
    SecretStr,
    field_validator,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import make_url
from sqlalchemy.exc import ArgumentError


class Environment(str, Enum):
    DEVELOPMENT = "dev"
    TESTING = "test"
    PRODUCTION = "prod"


class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class LogFormat(str, Enum):
    TEXT = "text"
    JSON = "json"


LOGGER_DEFAULTS = {
    Environment.DEVELOPMENT: (LogLevel.DEBUG, LogFormat.TEXT),
    Environment.TESTING: (LogLevel.INFO, LogFormat.JSON),
    Environment.PRODUCTION: (LogLevel.INFO, LogFormat.JSON),
}


class Settings(BaseSettings):
    # Application settings
    APP_NAME: str = "TRC: The Reusable Chat Service"
    APP_VERSION: str = "1.0.0"

    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    DEBUG: bool = True

    # Server settings
    HOST: str = "127.0.0.1"
    PORT: int = Field(default=8000, ge=1, le=65535)

    # Database configuration
    DATABASE_URL: str | None = None

    # Redis configuration
    REDIS_URL: str | None = None
    REDIS_ENABLED: bool = False

    # Security
    SECRET_KEY: SecretStr | None = None

    # Logger
    LOG_LEVEL: LogLevel = LogLevel.DEBUG
    LOG_FORMAT: LogFormat = LogFormat.TEXT

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        frozen=True,
    )

    @model_validator(mode="before")
    @classmethod
    def add_logger_configs(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        data = data.copy()

        raw_environment = data.get(
            "ENVIRONMENT", cls.model_fields["ENVIRONMENT"].get_default()
        )

        try:
            environment = Environment(raw_environment)
        except (ValueError, TypeError):
            return data  # Let Pydantic validate the invalid environment

        defaults = LOGGER_DEFAULTS.get(environment)

        if defaults is not None:
            default_level, default_format = defaults

            data.setdefault("LOG_LEVEL", default_level)
            data.setdefault("LOG_FORMAT", default_format)

        return data

    # Validate application name
    @field_validator("APP_NAME")
    @classmethod
    def validate_app_name(cls, value):
        if not value.strip():
            raise ValueError("APP_NAME cannot be empty")

        return value.strip()

    # Validate host
    @field_validator("HOST")
    @classmethod
    def validate_host(cls, value):
        if not value.strip():
            raise ValueError("HOST cannot be empty")

        if any(char.isspace() for char in value):
            raise ValueError("HOST contains invalid whitespace")

        return value

    # Validate database URL
    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value):

        if value is None:
            return value

        try:
            parsed = make_url(value)

            # Extract base scheme, ignoring driver suffix
            base_scheme = parsed.drivername.split("+")[0]

            allowed_schemes = {
                "postgresql",
                "mysql",
                "sqlite",
            }

            if base_scheme not in allowed_schemes:
                raise ValueError("Unsupported database scheme")

            # SQLite validation
            if base_scheme == "sqlite":
                # Supports:
                # sqlite://
                # sqlite:///:memory:
                # sqlite:///app.db
                # sqlite+pysqlite:///:memory:

                if parsed.host:
                    raise ValueError("SQLite URL must not contain a hostname")

                # None and :memory: represent in-memory databases.
                # File-backed SQLite requires a database path.

            else:
                # PostgreSQL and MySQL validation
                if not parsed.host:
                    raise ValueError("Database hostname is required")

                if not parsed.database:
                    raise ValueError("Database name is required")

                if (parsed.port is not None) and (not 1 <= parsed.port <= 65535):
                    raise ValueError("Invalid database port")

        except (ArgumentError, ValueError) as exc:
            raise ValueError(f"Invalid DATABASE_URL: {exc}") from exc

        return value

    # Validate Redis URL
    @field_validator("REDIS_URL")
    @classmethod
    def validate_redis_url(cls, value):

        if value is None:
            return value

        try:
            parsed = urlparse(value)

            # Only Redis and Redis TLS protocols
            if parsed.scheme not in {"redis", "rediss"}:
                raise ValueError("Unsupported Redis scheme")

            if not parsed.hostname:
                raise ValueError("Redis hostname is required")

            # Validate port if provided
            port = parsed.port

            if (port is not None) and (not 1 <= port <= 65535):
                raise ValueError("Invalid Redis port")

            # Validate Redis database index
            database = parsed.path.lstrip("/")

            if database and not database.isdigit():
                raise ValueError("Redis database index must be numeric")

        except ValueError as exc:
            raise ValueError(f"Invalid REDIS_URL: {exc}") from exc

        return value

    # Validate relationships between settings
    @model_validator(mode="after")
    def validate_environment_settings(self):

        # Redis requirement when enabled
        if self.REDIS_ENABLED and not self.REDIS_URL:
            raise ValueError("REDIS_URL is required when Redis is enabled")

        # Production security validation
        if self.ENVIRONMENT == Environment.PRODUCTION:
            if self.DEBUG:
                raise ValueError("DEBUG must be False in production")

            if not self.SECRET_KEY:
                raise ValueError("SECRET_KEY is required in production")

            secret = self.SECRET_KEY.get_secret_value()

            if len(secret) < 32:
                raise ValueError("SECRET_KEY must contain at least 32 characters")

        return self


settings = Settings()
