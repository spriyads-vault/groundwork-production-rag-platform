"""Application settings via pydantic-settings and environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All application settings, loaded from env vars with sensible defaults."""

    chunk_size: int = 512
    chunk_overlap: int = 50
    embedding_model: str = "all-MiniLM-L6-v2"
    chroma_collection_name: str = "documents"
    chroma_persist_directory: Path = Path("./chroma_data")

    model_config = {"env_prefix": "RAG_"}
