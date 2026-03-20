"""Tests for ChromaIndexer."""

import uuid

import chromadb
import pytest
from src.ingestion.indexer import ChromaIndexer
from src.ingestion.models import Chunk


@pytest.fixture()
def collection_name() -> str:
    return f"test_{uuid.uuid4().hex[:8]}"


@pytest.fixture()
def chroma_client() -> chromadb.ClientAPI:
    return chromadb.Client()


@pytest.fixture()
def indexer(chroma_client: chromadb.ClientAPI, collection_name: str) -> ChromaIndexer:
    return ChromaIndexer(client=chroma_client, collection_name=collection_name)


class TestChromaIndexer:
    def test_index_and_retrieve(
        self,
        indexer: ChromaIndexer,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        chunks = [
            Chunk(
                text="First chunk of text.",
                metadata={"source": "doc.txt", "page": 1, "chunk_index": 0},
            ),
            Chunk(
                text="Second chunk of text.",
                metadata={"source": "doc.txt", "page": 1, "chunk_index": 1},
            ),
        ]
        embeddings = [[0.1] * 384, [0.2] * 384]

        indexer.index(chunks, embeddings)

        collection = chroma_client.get_collection(collection_name)
        result = collection.get(include=["documents", "metadatas", "embeddings"])

        assert len(result["ids"]) == 2
        assert result["documents"] is not None
        assert "First chunk of text." in result["documents"]
        assert "Second chunk of text." in result["documents"]

    def test_metadata_stored_correctly(
        self,
        indexer: ChromaIndexer,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        chunks = [
            Chunk(
                text="Test chunk.",
                metadata={"source": "report.pdf", "page": 3, "chunk_index": 5},
            ),
        ]
        embeddings = [[0.5] * 384]

        indexer.index(chunks, embeddings)

        collection = chroma_client.get_collection(collection_name)
        result = collection.get(include=["metadatas"])
        meta = result["metadatas"]

        assert meta is not None
        assert len(meta) == 1
        assert meta[0]["source"] == "report.pdf"
        assert meta[0]["page"] == 3
        assert meta[0]["chunk_index"] == 5

    def test_ids_are_python_lists(
        self,
        indexer: ChromaIndexer,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        chunks = [
            Chunk(
                text="A chunk.",
                metadata={"source": "a.txt", "page": 1, "chunk_index": 0},
            ),
        ]
        embeddings = [[0.1] * 384]

        indexer.index(chunks, embeddings)

        collection = chroma_client.get_collection(collection_name)
        result = collection.get()
        assert isinstance(result["ids"], list)

    def test_empty_chunks_no_error(self, indexer: ChromaIndexer) -> None:
        indexer.index([], [])

    def test_upsert_overwrites(
        self,
        indexer: ChromaIndexer,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        chunk = Chunk(
            text="Original text.",
            metadata={"source": "doc.txt", "page": 1, "chunk_index": 0},
        )
        indexer.index([chunk], [[0.1] * 384])

        updated_chunk = Chunk(
            text="Updated text.",
            metadata={"source": "doc.txt", "page": 1, "chunk_index": 0},
        )
        indexer.index([updated_chunk], [[0.2] * 384])

        collection = chroma_client.get_collection(collection_name)
        result = collection.get(include=["documents"])
        assert result["documents"] is not None
        assert len(result["documents"]) == 1
        assert result["documents"][0] == "Updated text."
