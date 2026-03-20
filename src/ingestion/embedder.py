"""Text embedding using sentence-transformers."""

import logging
from typing import Protocol

from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class Embedder(Protocol):
    """Protocol for embedding text into vectors."""

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class SentenceTransformerEmbedder:
    """Wraps sentence-transformers SentenceTransformer for embedding."""

    def __init__(self, model: SentenceTransformer) -> None:
        self._model = model

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Encode texts into embedding vectors as Python lists."""
        if not texts:
            return []
        embeddings = self._model.encode(texts)
        result: list[list[float]] = [
            embedding.tolist() for embedding in embeddings
        ]
        logger.info("Embedded %d texts", len(texts))
        return result
