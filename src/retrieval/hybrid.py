"""Hybrid retriever combining BM25 and vector search via RRF."""

import logging

from src.retrieval.base import BaseRetriever
from src.retrieval.fusion import RRFFusion
from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class HybridRetriever:
    """Runs BM25 and vector retrievers, fuses results via RRF."""

    def __init__(
        self,
        bm25_retriever: BaseRetriever,
        vector_retriever: BaseRetriever,
        fusion: RRFFusion,
        default_top_k: int = 5,
    ) -> None:
        self._bm25 = bm25_retriever
        self._vector = vector_retriever
        self._fusion = fusion
        self._default_top_k = default_top_k

    def retrieve(
        self, query: str, top_k: int | None = None
    ) -> list[ScoredChunk]:
        """Retrieve chunks using hybrid BM25 + vector search."""
        k = top_k if top_k is not None else self._default_top_k
        fetch_k = k * 3

        bm25_results = self._bm25.retrieve(query, fetch_k)
        vector_results = self._vector.retrieve(query, fetch_k)

        logger.info(
            "BM25 returned %d, vector returned %d chunks",
            len(bm25_results),
            len(vector_results),
        )

        fused = self._fusion.fuse([bm25_results, vector_results])
        return fused[:k]
