"""Tests for HybridRetriever using stub retrievers only."""

from src.ingestion.models import Chunk
from src.retrieval.base import BaseRetriever
from src.retrieval.fusion import RRFFusion
from src.retrieval.hybrid import HybridRetriever
from src.retrieval.models import ScoredChunk


class StubRetriever(BaseRetriever):
    """Stub retriever that returns canned results."""

    def __init__(self, results: list[ScoredChunk]) -> None:
        self._results = results
        self.call_count = 0
        self.last_top_k: int | None = None

    def retrieve(self, query: str, top_k: int) -> list[ScoredChunk]:
        self.call_count += 1
        self.last_top_k = top_k
        return self._results[:top_k]


def _make_scored_chunk(
    text: str,
    source: str = "doc.txt",
    page: int = 1,
    chunk_index: int = 0,
    score: float = 0.5,
) -> ScoredChunk:
    chunk = Chunk(
        text=text,
        metadata={"source": source, "page": page, "chunk_index": chunk_index},
    )
    return ScoredChunk(chunk=chunk, score=score)


class TestHybridRetriever:
    def test_both_retrievers_are_called(self) -> None:
        bm25 = StubRetriever([_make_scored_chunk("BM25 result")])
        vector = StubRetriever(
            [_make_scored_chunk("Vector result", chunk_index=1)]
        )
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
        )

        hybrid.retrieve("test query", top_k=5)

        assert bm25.call_count == 1
        assert vector.call_count == 1

    def test_results_are_fused(self) -> None:
        bm25 = StubRetriever([_make_scored_chunk("Shared", score=0.9)])
        vector = StubRetriever([_make_scored_chunk("Shared", score=0.8)])
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
        )

        results = hybrid.retrieve("test query", top_k=5)

        assert len(results) == 1
        assert results[0].chunk.text == "Shared"

    def test_top_k_limits_output(self) -> None:
        chunks = [
            _make_scored_chunk(f"Chunk {i}", chunk_index=i)
            for i in range(10)
        ]
        bm25 = StubRetriever(chunks[:5])
        vector = StubRetriever(chunks[5:])
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
        )

        results = hybrid.retrieve("test", top_k=3)

        assert len(results) == 3

    def test_default_top_k_from_constructor(self) -> None:
        chunks = [
            _make_scored_chunk(f"Chunk {i}", chunk_index=i)
            for i in range(20)
        ]
        bm25 = StubRetriever(chunks[:10])
        vector = StubRetriever(chunks[10:])
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
            default_top_k=7,
        )

        results = hybrid.retrieve("test")

        assert len(results) <= 7

    def test_fetch_window_is_top_k_times_three(self) -> None:
        bm25 = StubRetriever([])
        vector = StubRetriever([])
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
        )

        hybrid.retrieve("test", top_k=5)

        assert bm25.last_top_k == 15
        assert vector.last_top_k == 15

    def test_empty_retriever_results(self) -> None:
        bm25 = StubRetriever([])
        vector = StubRetriever([])
        fusion = RRFFusion(k=60)
        hybrid = HybridRetriever(
            bm25_retriever=bm25,
            vector_retriever=vector,
            fusion=fusion,
        )

        results = hybrid.retrieve("test", top_k=5)

        assert results == []
