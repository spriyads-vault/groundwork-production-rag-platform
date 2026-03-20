"""Tests for IngestionPipeline."""

import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from src.ingestion.models import Chunk, Document
from src.ingestion.pipeline import IngestionPipeline, IngestionResult


class FakeLoader:
    def __init__(self, documents: list[Document]) -> None:
        self._documents = documents

    def load(self, source_dir: Path) -> list[Document]:
        return self._documents


class FakeChunker:
    def __init__(self, chunks: list[Chunk]) -> None:
        self._chunks = chunks

    def chunk(self, documents: list[Document]) -> list[Chunk]:
        return self._chunks


class FakeEmbedder:
    def __init__(self, embeddings: list[list[float]]) -> None:
        self._embeddings = embeddings

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._embeddings


class FakeIndexer:
    def __init__(self) -> None:
        self.indexed_chunks: list[Chunk] = []
        self.indexed_embeddings: list[list[float]] = []

    def index(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        self.indexed_chunks = chunks
        self.indexed_embeddings = embeddings


class TestIngestionPipeline:
    def test_end_to_end_orchestration(self) -> None:
        documents = [
            Document(content="Doc 1", metadata={"source": "a.txt", "page": 1}),
            Document(content="Doc 2", metadata={"source": "b.txt", "page": 1}),
        ]
        chunks = [
            Chunk(
                text="Chunk 1",
                metadata={"source": "a.txt", "page": 1, "chunk_index": 0},
            ),
            Chunk(
                text="Chunk 2",
                metadata={"source": "b.txt", "page": 1, "chunk_index": 0},
            ),
        ]
        embeddings = [[0.1, 0.2], [0.3, 0.4]]

        fake_indexer = FakeIndexer()
        pipeline = IngestionPipeline(
            loader=FakeLoader(documents),
            chunker=FakeChunker(chunks),
            embedder=FakeEmbedder(embeddings),
            indexer=fake_indexer,
        )

        result = pipeline.run(Path("/fake/source"))

        assert result.documents_loaded == 2
        assert result.chunks_created == 2
        assert result.chunks_indexed == 2
        assert fake_indexer.indexed_chunks == chunks
        assert fake_indexer.indexed_embeddings == embeddings

    def test_result_dataclass(self) -> None:
        result = IngestionResult(
            documents_loaded=5,
            chunks_created=20,
            chunks_indexed=20,
        )
        assert result.documents_loaded == 5
        assert result.chunks_created == 20
        assert result.chunks_indexed == 20

    def test_logging_calls(self, caplog: "pytest.LogCaptureFixture") -> None:
        pipeline = IngestionPipeline(
            loader=FakeLoader([]),
            chunker=FakeChunker([]),
            embedder=FakeEmbedder([]),
            indexer=FakeIndexer(),
        )

        with caplog.at_level(logging.INFO):
            pipeline.run(Path("/fake"))

        assert any("Starting ingestion" in msg for msg in caplog.messages)
        assert any("Ingestion complete" in msg for msg in caplog.messages)

    def test_empty_pipeline(self) -> None:
        pipeline = IngestionPipeline(
            loader=FakeLoader([]),
            chunker=FakeChunker([]),
            embedder=FakeEmbedder([]),
            indexer=FakeIndexer(),
        )

        result = pipeline.run(Path("/fake"))

        assert result.documents_loaded == 0
        assert result.chunks_created == 0
        assert result.chunks_indexed == 0

    def test_dependencies_injected_not_instantiated(self) -> None:
        mock_loader = MagicMock()
        mock_loader.load.return_value = []
        mock_chunker = MagicMock()
        mock_chunker.chunk.return_value = []
        mock_embedder = MagicMock()
        mock_embedder.embed.return_value = []
        mock_indexer = MagicMock()

        pipeline = IngestionPipeline(
            loader=mock_loader,
            chunker=mock_chunker,
            embedder=mock_embedder,
            indexer=mock_indexer,
        )
        pipeline.run(Path("/fake"))

        mock_loader.load.assert_called_once()
        mock_chunker.chunk.assert_called_once()
        mock_embedder.embed.assert_called_once()
