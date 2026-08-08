import enum
import logging
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)

class Environment(str, enum.Enum):
    development = "development"
    staging = "staging"
    production = "production"

class Settings(BaseSettings):
    app_env: Environment = Field(..., alias="APP_ENV", description="Current runtime environment")
    port: int = Field(8000, alias="PORT", description="Application HTTP port")
    database_url: str = Field(..., alias="DATABASE_URL", description="PostgreSQL database connection string")
    log_level: str = Field("info", alias="LOG_LEVEL", description="Logging verbosity level")
    cors_origin: str = Field("*", alias="CORS_ORIGIN", description="Allowed CORS origin")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = ["debug", "info", "warning", "error"]
        if v.lower() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}, got '{v}'")
        return v.lower()

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


try:
    settings = Settings()
    logger.info(
        "Configuration loaded successfully",
        extra={
            "environment": settings.app_env.value,
            "port": settings.port,
            "log_level": settings.log_level,
        }
    )
except Exception as e:
    logger.critical(f"FATAL: Environment configuration validation failed! Error: {e}")
    raise SystemExit(1) from e

def get_settings() -> Settings:
    return settings


