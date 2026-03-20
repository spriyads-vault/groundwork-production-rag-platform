"""Data models for the ingestion pipeline."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Document:
    """A loaded document with content and provenance metadata."""

    content: str
    metadata: dict[str, str | int] = field(default_factory=dict)

    @property
    def source(self) -> str:
        """Source filename."""
        return str(self.metadata.get("source", ""))

    @property
    def page(self) -> int:
        """Page number."""
        return int(self.metadata.get("page", 1))


@dataclass(frozen=True)
class Chunk:
    """A text chunk with provenance metadata."""

    text: str
    metadata: dict[str, str | int] = field(default_factory=dict)

    @property
    def source(self) -> str:
        """Source filename."""
        return str(self.metadata.get("source", ""))

    @property
    def page(self) -> int:
        """Page number."""
        return int(self.metadata.get("page", 1))

    @property
    def chunk_index(self) -> int:
        """Sequential chunk index."""
        return int(self.metadata.get("chunk_index", 0))
