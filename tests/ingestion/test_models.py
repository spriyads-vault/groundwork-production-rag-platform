"""Tests for Document and Chunk dataclasses."""

import pytest
from src.ingestion.models import Chunk, Document


class TestDocument:
    def test_create_with_metadata(self) -> None:
        doc = Document(
            content="Hello world",
            metadata={"source": "test.txt", "page": 1},
        )
        assert doc.content == "Hello world"
        assert doc.source == "test.txt"
        assert doc.page == 1

    def test_default_metadata(self) -> None:
        doc = Document(content="Hello")
        assert doc.metadata == {}
        assert doc.source == ""
        assert doc.page == 1

    def test_frozen(self) -> None:
        doc = Document(content="Hello")
        with pytest.raises(AttributeError):
            doc.content = "Goodbye"  # type: ignore[misc]


class TestChunk:
    def test_create_with_metadata(self) -> None:
        chunk = Chunk(
            text="Some chunk text",
            metadata={"source": "doc.pdf", "page": 2, "chunk_index": 3},
        )
        assert chunk.text == "Some chunk text"
        assert chunk.source == "doc.pdf"
        assert chunk.page == 2
        assert chunk.chunk_index == 3

    def test_default_metadata(self) -> None:
        chunk = Chunk(text="Some text")
        assert chunk.metadata == {}
        assert chunk.source == ""
        assert chunk.page == 1
        assert chunk.chunk_index == 0

    def test_frozen(self) -> None:
        chunk = Chunk(text="Hello")
        with pytest.raises(AttributeError):
            chunk.text = "Goodbye"  # type: ignore[misc]
