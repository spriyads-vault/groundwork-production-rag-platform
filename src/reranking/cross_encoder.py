"""Cross-encoder reranker using sentence-transformers."""

import logging
import math

from sentence_transformers import CrossEncoder

from src.reranking.base import BaseReranker
from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class CrossEncoderReranker(BaseReranker):
    """Reranks chunks using a cross-encoder model for precise relevance scoring."""

    def __init__(
        self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    ) -> None:
        self._model = CrossEncoder(model_name)
        logger.info("Loaded cross-encoder model: %s", model_name)

    def rerank(
        self, query: str, chunks: list[ScoredChunk], top_n: int
    ) -> list[ScoredChunk]:
        """Rerank chunks using cross-encoder scores, returning top_n results."""
        if not chunks:
            return []

        pairs: list[list[str]] = [
            [query, chunk.chunk.text] for chunk in chunks
        ]
        logits = self._model.predict(pairs)

        scored: list[ScoredChunk] = []
        for chunk, logit in zip(chunks, logits, strict=True):
            normalised_score = 1.0 / (1.0 + math.exp(-float(logit)))
            scored.append(
                ScoredChunk(chunk=chunk.chunk, score=normalised_score)
            )

        scored.sort(key=lambda sc: sc.score, reverse=True)
        logger.info(
            "Reranked %d chunks, returning top %d", len(chunks), top_n
        )
        return scored[:top_n]
