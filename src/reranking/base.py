"""Abstract base class for rerankers."""

import logging
from abc import ABC, abstractmethod

from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class BaseReranker(ABC):
    """Abstract base reranker that all rerankers must implement."""

    @abstractmethod
    def rerank(
        self, query: str, chunks: list[ScoredChunk], top_n: int
    ) -> list[ScoredChunk]:
        """Rerank chunks by relevance to the query, returning the top_n."""
