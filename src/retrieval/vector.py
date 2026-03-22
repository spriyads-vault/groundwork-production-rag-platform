"""Vector similarity retriever backed by ChromaDB."""

import logging
from typing import Any

from src.ingestion.embedder import Embedder
from src.ingestion.models import Chunk
from src.retrieval.base import BaseRetriever
from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class VectorRetriever(BaseRetriever):
    """Retrieves chunks using vector similarity search via ChromaDB."""

    def __init__(self, collection: Any, embedder: Embedder) -> None:
        self._collection = collection
        self._embedder = embedder

    def retrieve(self, query: str, top_k: int) -> list[ScoredChunk]:
        """Embed the query and retrieve top_k similar chunks."""
        query_embedding = self._embedder.embed([query])
        result = self._collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        documents: list[str] = result["documents"][0] if result["documents"] else []
        metadatas: list[dict[str, Any]] = (
            result["metadatas"][0] if result["metadatas"] else []
        )
        distances: list[float] = (
            result["distances"][0] if result["distances"] else []
        )

        scored: list[ScoredChunk] = []
        for doc_text, meta, distance in zip(
            documents, metadatas, distances, strict=True
        ):
            chunk = Chunk(text=doc_text, metadata=dict(meta))
            score = 1.0 - distance
            scored.append(ScoredChunk(chunk=chunk, score=score))

        scored.sort(key=lambda sc: sc.score, reverse=True)
        logger.info("Vector retrieval returned %d chunks", len(scored))
        return scored
