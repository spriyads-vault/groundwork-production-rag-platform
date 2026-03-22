"""Tests for RRFFusion using fake ScoredChunk lists only."""

from src.ingestion.models import Chunk
from src.retrieval.fusion import RRFFusion
from src.retrieval.models import ScoredChunk


def _make_scored_chunk(
    text: str,
    source: str = "doc.txt",
    page: int = 1,
    chunk_index: int = 0,
    score: float = 0.5,
) -> ScoredChunk:
    """Helper to create a ScoredChunk for testing."""
    chunk = Chunk(
        text=text,
        metadata={"source": source, "page": page, "chunk_index": chunk_index},
    )
    return ScoredChunk(chunk=chunk, score=score)


class TestRRFFusion:
    def test_single_list_passthrough(self) -> None:
        items = [
            _make_scored_chunk("First", score=0.9),
            _make_scored_chunk("Second", chunk_index=1, score=0.5),
        ]
        fusion = RRFFusion(k=60)
        result = fusion.fuse([items])

        assert len(result) == 2
        assert result[0].chunk.text == "First"
        assert result[1].chunk.text == "Second"

    def test_two_lists_overlapping_chunks_merged(self) -> None:
        shared = _make_scored_chunk("Shared chunk", score=0.8)
        list_a = [
            shared,
            _make_scored_chunk("Only A", chunk_index=1, score=0.5),
        ]
        list_b = [
            _make_scored_chunk("Only B", chunk_index=2, score=0.7),
            _make_scored_chunk("Shared chunk", score=0.6),
        ]
        fusion = RRFFusion(k=60)
        result = fusion.fuse([list_a, list_b])

        result_texts = [r.chunk.text for r in result]
        assert result_texts.count("Shared chunk") == 1
        assert "Only A" in result_texts
        assert "Only B" in result_texts

    def test_rrf_scores_computed_correctly(self) -> None:
        list_a = [
            _make_scored_chunk("A1", score=0.9),
            _make_scored_chunk("A2", chunk_index=1, score=0.5),
        ]
        fusion = RRFFusion(k=60)
        result = fusion.fuse([list_a])

        assert abs(result[0].score - 1.0 / (60 + 1)) < 1e-9
        assert abs(result[1].score - 1.0 / (60 + 2)) < 1e-9

    def test_overlapping_rrf_scores_summed(self) -> None:
        chunk = _make_scored_chunk("Overlap", score=0.8)
        list_a = [chunk]
        list_b = [_make_scored_chunk("Other", chunk_index=1, score=0.3), chunk]

        fusion = RRFFusion(k=60)
        result = fusion.fuse([list_a, list_b])

        overlap_result = [r for r in result if r.chunk.text == "Overlap"]
        assert len(overlap_result) == 1
        expected = 1.0 / (60 + 1) + 1.0 / (60 + 2)
        assert abs(overlap_result[0].score - expected) < 1e-9

    def test_results_sorted_descending(self) -> None:
        list_a = [
            _make_scored_chunk("Low", score=0.1),
            _make_scored_chunk("High", chunk_index=1, score=0.9),
        ]
        list_b = [
            _make_scored_chunk("High", chunk_index=1, score=0.9),
            _make_scored_chunk("Low", score=0.1),
        ]
        fusion = RRFFusion(k=60)
        result = fusion.fuse([list_a, list_b])

        scores = [r.score for r in result]
        assert scores == sorted(scores, reverse=True)

    def test_empty_input_returns_empty_list(self) -> None:
        fusion = RRFFusion(k=60)
        result = fusion.fuse([])
        assert result == []

    def test_empty_lists_returns_empty(self) -> None:
        fusion = RRFFusion(k=60)
        result = fusion.fuse([[], []])
        assert result == []

    def test_k_parameter_is_respected(self) -> None:
        items = [_make_scored_chunk("Item", score=0.5)]

        fusion_default = RRFFusion(k=60)
        result_default = fusion_default.fuse([items])

        fusion_custom = RRFFusion(k=10)
        result_custom = fusion_custom.fuse([items])

        assert abs(result_default[0].score - 1.0 / (60 + 1)) < 1e-9
        assert abs(result_custom[0].score - 1.0 / (10 + 1)) < 1e-9
