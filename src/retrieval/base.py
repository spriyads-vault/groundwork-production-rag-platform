"""Abstract base class for retrievers."""

import logging
from abc import ABC, abstractmethod

from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class BaseRetriever(ABC):
    """Abstract base retriever that all retrievers must implement."""

    @abstractmethod
    def retrieve(self, query: str, top_k: int) -> list[ScoredChunk]:
        """Retrieve the top_k most relevant chunks for the given query."""
