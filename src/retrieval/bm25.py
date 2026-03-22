"""BM25 keyword retriever backed by ChromaDB document store."""

import logging
from typing import Any

from rank_bm25 import BM25Okapi

from src.ingestion.models import Chunk
from src.retrieval.base import BaseRetriever
from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class BM25Retriever(BaseRetriever):
    """Retrieves chunks using BM25 keyword matching.

    Loads all documents from a ChromaDB collection on init,
    tokenises them, and builds a BM25Okapi index for scoring.
    """

    def __init__(self, collection: Any) -> None:
        self._collection = collection
        self._chunks: list[Chunk] = []
        self._tokenised_corpus: list[list[str]] = []
        self._index: BM25Okapi | None = None
        self._build_index()

    def _build_index(self) -> None:
        """Load documents from ChromaDB and build the BM25 index."""
        result = self._collection.get(include=["documents", "metadatas"])
        documents: list[str] = result["documents"] or []
        metadatas: list[dict[str, Any]] = result["metadatas"] or []

        for doc_text, meta in zip(documents, metadatas, strict=True):
            self._chunks.append(
                Chunk(text=doc_text, metadata=dict(meta))
            )

        self._tokenised_corpus = [
            doc.lower().split() for doc in documents
        ]

        if self._tokenised_corpus:
            self._index = BM25Okapi(self._tokenised_corpus)

        logger.info(
            "Built BM25 index with %d documents", len(self._chunks)
        )

    def retrieve(self, query: str, top_k: int) -> list[ScoredChunk]:
        """Retrieve top_k chunks ranked by BM25 score."""
        if not self._chunks or self._index is None:
            return []

        tokenised_query = query.lower().split()
        raw_scores: list[float] = self._index.get_scores(
            tokenised_query
        ).tolist()

        max_score = max(raw_scores) if raw_scores else 0.0
        if max_score <= 0.0:
            return []

        scored = [
            ScoredChunk(chunk=chunk, score=score / max_score)
            for chunk, score in zip(self._chunks, raw_scores, strict=True)
            if score > 0.0
        ]

        scored.sort(key=lambda sc: sc.score, reverse=True)
        return scored[:top_k]
