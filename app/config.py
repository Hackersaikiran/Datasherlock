"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", env_file=".env")

    mongodb_uri: str = Field(..., validation_alias="MONGODB_URI")
    mongodb_db_name: str = Field("datasherlock", validation_alias="MONGODB_DB_NAME")
    hf_api_key: str | None = Field(None, validation_alias="HF_API_KEY")
    hf_model: str = Field("mistralai/Mistral-7B-Instruct-v0.2", validation_alias="HF_MODEL")
    hf_api_url: str = Field("https://api-inference.huggingface.co/models", validation_alias="HF_API_URL")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")


settings = Settings()
