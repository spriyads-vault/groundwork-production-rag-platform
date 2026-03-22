"""Reciprocal Rank Fusion for combining retriever results."""

import logging
from collections import defaultdict

from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


def _chunk_key(sc: ScoredChunk) -> tuple[str, str, int, int]:
    """Create a deduplication key from chunk content and metadata."""
    chunk = sc.chunk
    return (chunk.text, chunk.source, chunk.page, chunk.chunk_index)


class RRFFusion:
    """Fuses ranked lists from multiple retrievers using RRF.

    RRF score = 1 / (k + rank), where rank is 1-indexed.
    Chunks appearing in multiple lists have their scores summed.
    """

    def __init__(self, k: int = 60) -> None:
        self._k = k

    def fuse(
        self, results: list[list[ScoredChunk]]
    ) -> list[ScoredChunk]:
        """Fuse multiple ranked lists into a single list via RRF."""
        rrf_scores: dict[tuple[str, str, int, int], float] = defaultdict(
            float
        )
        chunk_map: dict[tuple[str, str, int, int], ScoredChunk] = {}

        for ranked_list in results:
            for rank, sc in enumerate(ranked_list, start=1):
                key = _chunk_key(sc)
                rrf_scores[key] += 1.0 / (self._k + rank)
                chunk_map[key] = sc

        fused = [
            ScoredChunk(chunk=chunk_map[key].chunk, score=score)
            for key, score in rrf_scores.items()
        ]

        fused.sort(key=lambda sc: sc.score, reverse=True)
        logger.info("RRF fusion produced %d chunks", len(fused))
        return fused
