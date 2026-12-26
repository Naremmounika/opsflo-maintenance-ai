from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Resolve paths from this file, not from the terminal's current directory.
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data"
MANUALS_DIR = DATA_DIR / "maintenance-manuals"
CHROMA_DIR = DATA_DIR / "chroma_db"


class Settings(BaseSettings):
    APP_NAME: str = "OpsFlo Maintenance RAG Assistant"
    APP_VERSION: str = "1.0.0"

    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_CHAT_MODEL: str = "qwen2.5:3b-instruct"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text:latest"

    CHUNK_SIZE: int = 900
    CHUNK_OVERLAP: int = 150

    CHROMA_COLLECTION_NAME: str = "maintenance_knowledge"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()