"""Data models for the retrieval pipeline."""

from dataclasses import dataclass

from src.ingestion.models import Chunk


@dataclass(frozen=True)
class ScoredChunk:
    """A retrieved chunk with its relevance score."""

    chunk: Chunk
    score: float
