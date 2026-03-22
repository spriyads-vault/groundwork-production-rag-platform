"""Tests for CrossEncoderReranker with mocked CrossEncoder."""

import math
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from src.ingestion.models import Chunk
from src.reranking.cross_encoder import CrossEncoderReranker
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


@patch("src.reranking.cross_encoder.CrossEncoder")
class TestCrossEncoderReranker:
    def test_rerank_returns_sorted_by_normalised_score_descending(
        self, mock_ce_cls: MagicMock
    ) -> None:
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array([-1.0, 2.0, 0.0])

        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk("low", chunk_index=0),
            _make_scored_chunk("high", chunk_index=1),
            _make_scored_chunk("mid", chunk_index=2),
        ]

        result = reranker.rerank("test query", chunks, top_n=3)

        scores = [r.score for r in result]
        assert scores == sorted(scores, reverse=True)
        assert result[0].chunk.text == "high"
        assert result[2].chunk.text == "low"

    def test_top_n_is_respected(self, mock_ce_cls: MagicMock) -> None:
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array([3.0, 1.0, 2.0, 0.0])

        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk(f"chunk_{i}", chunk_index=i) for i in range(4)
        ]

        result = reranker.rerank("query", chunks, top_n=2)

        assert len(result) == 2

    def test_new_scored_chunk_instances_created(
        self, mock_ce_cls: MagicMock
    ) -> None:
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array([1.0])

        reranker = CrossEncoderReranker()
        original = _make_scored_chunk("text", score=0.5)

        result = reranker.rerank("query", [original], top_n=1)

        assert result[0] is not original
        assert result[0].chunk is original.chunk
        assert result[0].score != original.score

    def test_empty_input_returns_empty_list(
        self, mock_ce_cls: MagicMock
    ) -> None:
        reranker = CrossEncoderReranker()

        result = reranker.rerank("query", [], top_n=5)

        assert result == []
        mock_ce_cls.return_value.predict.assert_not_called()

    def test_sigmoid_normalisation_is_correct(
        self, mock_ce_cls: MagicMock
    ) -> None:
        logits = [-2.0, 0.0, 2.0, 5.0]
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array(logits)

        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk(f"chunk_{i}", chunk_index=i)
            for i in range(len(logits))
        ]

        result = reranker.rerank("query", chunks, top_n=len(logits))

        result_by_index = sorted(result, key=lambda r: r.chunk.chunk_index)
        for sc, logit in zip(result_by_index, logits, strict=True):
            expected = 1.0 / (1.0 + math.exp(-logit))
            assert abs(sc.score - expected) < 1e-9

    def test_all_scores_in_zero_one_range(
        self, mock_ce_cls: MagicMock
    ) -> None:
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array([-10.0, 0.0, 10.0])

        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk(f"chunk_{i}", chunk_index=i) for i in range(3)
        ]

        result = reranker.rerank("query", chunks, top_n=3)

        for sc in result:
            assert 0.0 <= sc.score <= 1.0

    def test_query_text_pairs_constructed_correctly(
        self, mock_ce_cls: MagicMock
    ) -> None:
        mock_model = mock_ce_cls.return_value
        mock_model.predict.return_value = np.array([0.5, 0.3])

        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk("first passage", chunk_index=0),
            _make_scored_chunk("second passage", chunk_index=1),
        ]

        reranker.rerank("my query", chunks, top_n=2)

        mock_model.predict.assert_called_once()
        pairs = mock_model.predict.call_args[0][0]
        assert pairs == [
            ["my query", "first passage"],
            ["my query", "second passage"],
        ]

    def test_custom_model_name_passed_to_cross_encoder(
        self, mock_ce_cls: MagicMock
    ) -> None:
        CrossEncoderReranker(model_name="custom/model")
        mock_ce_cls.assert_called_once_with("custom/model")

    def test_default_model_name(self, mock_ce_cls: MagicMock) -> None:
        CrossEncoderReranker()
        mock_ce_cls.assert_called_once_with(
            "cross-encoder/ms-marco-MiniLM-L-6-v2"
        )


@pytest.mark.integration
class TestCrossEncoderRerankerIntegration:
    def test_real_model_output_shape_and_score_range(self) -> None:
        reranker = CrossEncoderReranker()
        chunks = [
            _make_scored_chunk("Python is a programming language", chunk_index=0),
            _make_scored_chunk("The weather is sunny today", chunk_index=1),
            _make_scored_chunk("Python was created by Guido", chunk_index=2),
        ]

        result = reranker.rerank("What is Python?", chunks, top_n=2)

        assert isinstance(result, list)
        assert len(result) <= 2
        for sc in result:
            assert isinstance(sc, ScoredChunk)
            assert 0.0 <= sc.score <= 1.0

        scores = [r.score for r in result]
        assert scores == sorted(scores, reverse=True)
