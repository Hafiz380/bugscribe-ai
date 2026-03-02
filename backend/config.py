from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    anthropic_api_key: str = Field(default="")
    openai_api_key: str = Field(default="")
    secret_key: str = Field(default="change_this_secret")
    database_url: str = Field(default="sqlite:///./bugscribe.db")
    ai_provider: str = Field(default="anthropic")
    port: int = Field(default=8000)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> Settings:
    """Return application settings loaded from environment."""
    try:
        return Settings()
    except Exception as exc:
        raise RuntimeError(f"Failed to load settings: {exc}") from exc


settings = get_settings()
