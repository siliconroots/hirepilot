from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "SiliconRoots HirePilot"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = Field(default="postgresql+psycopg://hirepilot:hirepilot@postgres:5432/hirepilot")
    redis_url: str = Field(default="redis://redis:6379/0")
    celery_broker_url: str = Field(default="redis://redis:6379/1")
    celery_result_backend: str = Field(default="redis://redis:6379/2")
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3.1:8b"
    resume_source_path: str = "/data/resume.pdf"
    uploads_dir: str = "/data/uploads"
    generated_assets_dir: str = "/data/generated"
    application_submission_enabled: bool = False
    rate_limit: str = "120/minute"


@lru_cache
def get_settings() -> Settings:
    return Settings()
