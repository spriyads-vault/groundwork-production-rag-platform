"""Tests for API routes using TestClient with mocked dependencies."""

import io
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from src.api.deps import (
    get_generator,
    get_ingestion_pipeline,
    get_reranker,
    get_retriever,
    get_settings,
)
from src.config import Settings
from src.generation.models import Citation as DomainCitation
from src.generation.models import GenerationResult
from src.ingestion.models import Chunk
from src.ingestion.pipeline import IngestionResult
from src.main import app
from src.retrieval.models import ScoredChunk


def _make_scored_chunk(
    text: str = "chunk text",
    source: str = "doc.pdf",
    page: int = 1,
    score: float = 0.9,
) -> ScoredChunk:
    chunk = Chunk(
        text=text,
        metadata={"source": source, "page": page, "chunk_index": 0},
    )
    return ScoredChunk(chunk=chunk, score=score)


def _mock_retriever() -> MagicMock:
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        _make_scored_chunk("chunk 1"),
        _make_scored_chunk("chunk 2"),
    ]
    return retriever


def _mock_reranker() -> MagicMock:
    reranker = MagicMock()
    reranker.rerank.return_value = [_make_scored_chunk("chunk 1")]
    return reranker


def _mock_generator() -> MagicMock:
    generator = MagicMock()
    generator.generate.return_value = GenerationResult(
        answer="RAG is great. [Source: doc.pdf, page 1]",
        citations=[DomainCitation(source="doc.pdf", page=1)],
    )
    return generator


def _mock_settings() -> Settings:
    return Settings()


def _mock_pipeline() -> MagicMock:
    pipeline = MagicMock()
    pipeline.run.return_value = IngestionResult(
        documents_loaded=1,
        chunks_created=5,
        chunks_indexed=5,
    )
    return pipeline


def _create_test_client() -> TestClient:
    app.dependency_overrides[get_retriever] = _mock_retriever
    app.dependency_overrides[get_reranker] = _mock_reranker
    app.dependency_overrides[get_generator] = _mock_generator
    app.dependency_overrides[get_settings] = _mock_settings
    app.dependency_overrides[get_ingestion_pipeline] = _mock_pipeline
    return TestClient(app)


class TestAskEndpoint:
    """Tests for POST /api/ask."""

    def test_ask(self) -> None:
        client = _create_test_client()
        response = client.post(
            "/api/ask", json={"question": "What is RAG?"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert len(data["citations"]) >= 1
        assert data["latency_ms"] >= 0

    def test_ask_empty_question(self) -> None:
        client = _create_test_client()
        response = client.post("/api/ask", json={"question": ""})
        assert response.status_code == 422


class TestIngestEndpoint:
    """Tests for POST /api/ingest."""

    def test_ingest(self) -> None:
        client = _create_test_client()
        file_content = b"Hello world document content."
        response = client.post(
            "/api/ingest",
            files={"file": ("test.txt", io.BytesIO(file_content), "text/plain")},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["chunks_added"] == 5
        assert data["source"] == "test.txt"


class TestHealthEndpoint:
    """Tests for GET /api/health."""

    def test_health(self) -> None:
        client = _create_test_client()
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["version"] == "1.0.0"


class TestEvalLatestEndpoint:
    """Tests for GET /api/eval/latest."""

    def test_eval_latest(self) -> None:
        client = _create_test_client()
        response = client.get("/api/eval/latest")
        assert response.status_code == 200
        data = response.json()
        assert data["faithfulness"] == 0.0
        assert data["answer_relevancy"] == 0.0
        assert data["passed"] is False
        assert data["message"] == "Evaluation not yet configured"
