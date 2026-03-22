"""Tests for BaseReranker ABC."""

import pytest
from src.reranking.base import BaseReranker
from src.retrieval.models import ScoredChunk


class TestBaseReranker:
    def test_cannot_instantiate_directly(self) -> None:
        with pytest.raises(TypeError):
            BaseReranker()  # type: ignore[abstract]

    def test_concrete_subclass_must_implement_rerank(self) -> None:
        class IncompleteReranker(BaseReranker):
            pass

        with pytest.raises(TypeError):
            IncompleteReranker()  # type: ignore[abstract]

    def test_concrete_subclass_with_rerank_can_be_instantiated(self) -> None:
        class ConcreteReranker(BaseReranker):
            def rerank(
                self,
                query: str,
                chunks: list[ScoredChunk],
                top_n: int,
            ) -> list[ScoredChunk]:
                return chunks[:top_n]

        reranker = ConcreteReranker()
        assert isinstance(reranker, BaseReranker)
