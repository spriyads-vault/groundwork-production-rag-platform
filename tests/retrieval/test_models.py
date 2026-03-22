"""Tests for ScoredChunk model."""

import pytest
from src.ingestion.models import Chunk
from src.retrieval.models import ScoredChunk


class TestScoredChunk:
    def test_creation(self) -> None:
        chunk = Chunk(
            text="Hello world",
            metadata={"source": "doc.txt", "page": 1, "chunk_index": 0},
        )
        scored = ScoredChunk(chunk=chunk, score=0.95)

        assert scored.chunk is chunk
        assert scored.score == 0.95

    def test_frozen_immutability(self) -> None:
        chunk = Chunk(
            text="Test",
            metadata={"source": "a.txt", "page": 1, "chunk_index": 0},
        )
        scored = ScoredChunk(chunk=chunk, score=0.5)

        with pytest.raises(AttributeError):
            scored.score = 0.9  # type: ignore[misc]

        with pytest.raises(AttributeError):
            scored.chunk = chunk  # type: ignore[misc]

    def test_score_zero(self) -> None:
        chunk = Chunk(
            text="Low relevance",
            metadata={"source": "b.txt", "page": 2, "chunk_index": 1},
        )
        scored = ScoredChunk(chunk=chunk, score=0.0)
        assert scored.score == 0.0

    def test_score_one(self) -> None:
        chunk = Chunk(
            text="Perfect match",
            metadata={"source": "c.txt", "page": 1, "chunk_index": 0},
        )
        scored = ScoredChunk(chunk=chunk, score=1.0)
        assert scored.score == 1.0

    def test_chunk_metadata_accessible(self) -> None:
        chunk = Chunk(
            text="Meta test",
            metadata={"source": "report.pdf", "page": 3, "chunk_index": 5},
        )
        scored = ScoredChunk(chunk=chunk, score=0.7)

        assert scored.chunk.source == "report.pdf"
        assert scored.chunk.page == 3
        assert scored.chunk.chunk_index == 5
