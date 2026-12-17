from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CRI_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Company Research Intelligence"
    version: str = "0.1.0"
    environment: str = "development"
    database_url: str = "sqlite:///./cri.db"
    api_prefix: str = "/api/v1"
    frontend_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173"]
    http_user_agent: str = (
        "CRI/0.1 (+https://github.com/Jostte12/company-research-intelligence)"
    )
    http_timeout_seconds: float = 20.0
    http_max_bytes: int = 2_000_000
    credential_encryption_key: str | None = None
    ai_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:0.5b"
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-sonnet-4-6"
    openrouter_model: str | None = None
    rea_base_url: str | None = None
    rea_api_key: str | None = None

    @field_validator("frontend_origins", mode="before")
    @classmethod
    def parse_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
