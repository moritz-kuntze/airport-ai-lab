"""Application settings, read from environment variables and the .env file."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All settings in one place. Values come from the environment or from .env."""

    model_config = SettingsConfigDict(
        env_prefix="AIRPORT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    opensky_timeout_s: float = Field(default=10.0, gt=0, le=60)
    reports_dir: Path = Path("reports")

    azure_openai_endpoint: str | None = Field(default=None, alias="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_key: SecretStr | None = Field(default=None, alias="AZURE_OPENAI_API_KEY")

    @field_validator("azure_openai_endpoint", "azure_openai_api_key", mode="before")
    @classmethod
    def empty_means_not_set(cls, value: object) -> object:
        """Treat an empty value in .env as 'not configured'."""
        if isinstance(value, str) and value.strip() == "":
            return None
        return value
