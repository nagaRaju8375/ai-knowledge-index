from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    chat_model: str = "gpt-4o-mini"
    database_path: str = "knowledge_inbox.db"
    chunk_size: int = 500       # characters
    chunk_overlap: int = 100    # characters
    top_k: int = 4
    request_timeout_seconds: float = 10.0


settings = Settings()
