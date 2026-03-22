"""Tests for dependency-injection factories."""

from src.api.deps import get_settings
from src.config import Settings


class TestGetSettings:
    """Tests for the get_settings factory."""

    def test_returns_settings_instance(self) -> None:
        get_settings.cache_clear()
        result = get_settings()
        assert isinstance(result, Settings)

    def test_singleton_via_lru_cache(self) -> None:
        get_settings.cache_clear()
        first = get_settings()
        second = get_settings()
        assert first is second


class TestFactoryImports:
    """Smoke tests that all factories are importable and callable references."""

    def test_get_retriever_importable(self) -> None:
        from src.api.deps import get_retriever
        assert callable(get_retriever)

    def test_get_reranker_importable(self) -> None:
        from src.api.deps import get_reranker
        assert callable(get_reranker)

    def test_get_generator_importable(self) -> None:
        from src.api.deps import get_generator
        assert callable(get_generator)

    def test_get_ingestion_pipeline_importable(self) -> None:
        from src.api.deps import get_ingestion_pipeline
        assert callable(get_ingestion_pipeline)
