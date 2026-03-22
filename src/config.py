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
    retrieval_top_k: int = 5
    rrf_k: int = 60
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    reranker_top_n: int = 5
    llm_model: str = "claude-sonnet-4-6"
    llm_max_tokens: int = 1024
    llm_temperature: float = 0.0
    eval_faithfulness_threshold: float = 0.85
    eval_relevancy_threshold: float = 0.80
    anthropic_api_key: str = ""
    app_version: str = "1.0.0"

    model_config = {"env_prefix": "RAG_"}
