"""Ingestion pipeline orchestrating load, chunk, embed, and index stages."""

import logging
from dataclasses import dataclass
from pathlib import Path

from src.ingestion.chunker import Chunker
from src.ingestion.embedder import Embedder
from src.ingestion.indexer import Indexer
from src.ingestion.loader import DocumentLoader

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class IngestionResult:
    """Summary of an ingestion pipeline run."""

    documents_loaded: int
    chunks_created: int
    chunks_indexed: int


class IngestionPipeline:
    """Orchestrates document ingestion: load -> chunk -> embed -> index."""

    def __init__(
        self,
        loader: DocumentLoader,
        chunker: Chunker,
        embedder: Embedder,
        indexer: Indexer,
    ) -> None:
        self._loader = loader
        self._chunker = chunker
        self._embedder = embedder
        self._indexer = indexer

    def run(self, source_dir: Path) -> IngestionResult:
        """Execute the full ingestion pipeline."""
        logger.info("Starting ingestion from %s", source_dir)

        documents = self._loader.load(source_dir)
        logger.info("Loaded %d documents", len(documents))

        chunks = self._chunker.chunk(documents)
        logger.info("Created %d chunks", len(chunks))

        texts = [chunk.text for chunk in chunks]
        embeddings = self._embedder.embed(texts)
        logger.info("Generated %d embeddings", len(embeddings))

        self._indexer.index(chunks, embeddings)
        logger.info("Indexing complete")

        result = IngestionResult(
            documents_loaded=len(documents),
            chunks_created=len(chunks),
            chunks_indexed=len(chunks),
        )
        logger.info(
            "Ingestion complete: %d docs, %d chunks",
            result.documents_loaded,
            result.chunks_created,
        )
        return result
