from pydantic_settings import BaseSettings, SettingsConfigDict

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    chat_model_api_key: str
    embedding_model_api_key: str
    chat_model: str = "gemini-3.5-flash-lite"
    chat_model_provider: str = "google_genai"
    embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 768
    database_url: str
    sql_echo: bool = False
    chunk_size: int = 850
    chunk_overlap: int = 75
    max_distance: float = 0.25
    billing_id: str = "demo-billing-1"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", case_sensitive=False, extra="ignore"
    )


settings = Settings()
