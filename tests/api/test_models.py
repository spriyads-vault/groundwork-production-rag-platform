"""Tests for API Pydantic models."""

import pytest
from pydantic import ValidationError
from src.api.models import (
    AskRequest,
    AskResponse,
    Citation,
    EvalScoresResponse,
    HealthResponse,
    IngestResponse,
)


class TestAskRequest:
    """Tests for the AskRequest model."""

    def test_valid_question(self) -> None:
        req = AskRequest(question="What is RAG?")
        assert req.question == "What is RAG?"

    def test_blank_question_rejected(self) -> None:
        with pytest.raises(ValidationError):
            AskRequest(question="")

    def test_too_long_question_rejected(self) -> None:
        with pytest.raises(ValidationError):
            AskRequest(question="x" * 1001)


class TestCitation:
    """Tests for the Citation model."""

    def test_round_trip_serialisation(self) -> None:
        citation = Citation(source="doc.pdf", page=3)
        data = citation.model_dump()
        restored = Citation.model_validate(data)
        assert restored.source == "doc.pdf"
        assert restored.page == 3


class TestAskResponse:
    """Tests for the AskResponse model."""

    def test_valid_with_citations_and_latency(self) -> None:
        resp = AskResponse(
            answer="RAG stands for Retrieval Augmented Generation.",
            citations=[Citation(source="intro.pdf", page=1)],
            latency_ms=150,
        )
        assert resp.answer == "RAG stands for Retrieval Augmented Generation."
        assert len(resp.citations) == 1
        assert resp.latency_ms == 150


class TestIngestResponse:
    """Tests for the IngestResponse model."""

    def test_valid_construction(self) -> None:
        resp = IngestResponse(chunks_added=42, source="guide.pdf")
        assert resp.chunks_added == 42
        assert resp.source == "guide.pdf"


class TestHealthResponse:
    """Tests for the HealthResponse model."""

    def test_valid_construction(self) -> None:
        resp = HealthResponse(status="ok", version="1.0.0")
        assert resp.status == "ok"
        assert resp.version == "1.0.0"


class TestEvalScoresResponse:
    """Tests for the EvalScoresResponse model."""

    def test_valid_construction(self) -> None:
        resp = EvalScoresResponse(
            faithfulness=0.92,
            answer_relevancy=0.88,
            passed=True,
        )
        assert resp.faithfulness == 0.92
        assert resp.answer_relevancy == 0.88
        assert resp.passed is True
