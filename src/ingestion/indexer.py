"""ChromaDB indexing for document chunks."""

import logging
from typing import Any, Protocol

from src.ingestion.models import Chunk

logger = logging.getLogger(__name__)


class Indexer(Protocol):
    """Protocol for indexing chunks into a vector store."""

    def index(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None: ...


class ChromaIndexer:
    """Indexes chunks and embeddings into a ChromaDB collection."""

    def __init__(
        self,
        client: Any,
        collection_name: str = "documents",
    ) -> None:
        self._client = client
        self._collection_name = collection_name

    def index(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        """Upsert chunks with embeddings into ChromaDB."""
        if not chunks:
            logger.warning("No chunks to index")
            return

        collection = self._client.get_or_create_collection(
            name=self._collection_name
        )

        ids: list[str] = [
            f"{chunk.source}_{chunk.page}_{chunk.chunk_index}"
            for chunk in chunks
        ]
        documents: list[str] = [chunk.text for chunk in chunks]
        metadatas: list[dict[str, str | int]] = [
            dict(chunk.metadata) for chunk in chunks
        ]

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        logger.info(
            "Indexed %d chunks into collection '%s'",
            len(chunks),
            self._collection_name,
        )
