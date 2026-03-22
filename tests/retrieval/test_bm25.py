"""Tests for BM25Retriever using in-memory ChromaDB."""

import uuid

import chromadb
import pytest
from src.retrieval.bm25 import BM25Retriever


@pytest.fixture()
def collection_name() -> str:
    return f"test_{uuid.uuid4().hex[:8]}"


@pytest.fixture()
def chroma_client() -> chromadb.ClientAPI:
    return chromadb.Client()


def _seed_collection(
    client: chromadb.ClientAPI,
    name: str,
    texts: list[str],
    metadatas: list[dict[str, str | int]],
) -> None:
    """Helper to populate a ChromaDB collection with test data."""
    collection = client.get_or_create_collection(name=name)
    ids = [f"doc_{i}" for i in range(len(texts))]
    embeddings = [[0.1 * (i + 1)] * 384 for i in range(len(texts))]
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


class TestBM25Retriever:
    def test_relevant_query_returns_matching_chunks(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        texts = [
            "Python is a programming language",
            "Java is used for enterprise applications",
            "Python web frameworks include Django and Flask",
        ]
        metadatas = [
            {"source": "lang.txt", "page": 1, "chunk_index": 0},
            {"source": "lang.txt", "page": 1, "chunk_index": 1},
            {"source": "lang.txt", "page": 2, "chunk_index": 0},
        ]
        _seed_collection(chroma_client, collection_name, texts, metadatas)

        collection = chroma_client.get_collection(collection_name)
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("Python programming", top_k=2)

        assert len(results) == 2
        result_texts = [r.chunk.text for r in results]
        assert "Python is a programming language" in result_texts

    def test_scores_in_zero_one_range(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        texts = [
            "Machine learning algorithms",
            "Deep learning neural networks",
            "Supervised learning methods",
        ]
        metadatas = [
            {"source": "ml.txt", "page": 1, "chunk_index": i}
            for i in range(3)
        ]
        _seed_collection(chroma_client, collection_name, texts, metadatas)

        collection = chroma_client.get_collection(collection_name)
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("learning", top_k=10)

        for r in results:
            assert 0.0 <= r.score <= 1.0

    def test_top_k_is_respected(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        texts = [f"Document number {i} about testing" for i in range(10)]
        metadatas = [
            {"source": "bulk.txt", "page": 1, "chunk_index": i}
            for i in range(10)
        ]
        _seed_collection(chroma_client, collection_name, texts, metadatas)

        collection = chroma_client.get_collection(collection_name)
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("testing", top_k=3)

        assert len(results) <= 3

    def test_empty_collection_returns_empty_list(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        collection = chroma_client.get_or_create_collection(
            name=collection_name
        )
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("anything", top_k=5)

        assert results == []

    def test_no_matches_returns_empty_list(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        texts = ["Alpha beta gamma"]
        metadatas = [{"source": "greek.txt", "page": 1, "chunk_index": 0}]
        _seed_collection(chroma_client, collection_name, texts, metadatas)

        collection = chroma_client.get_collection(collection_name)
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("zzzzxyzzy", top_k=5)

        assert results == []

    def test_chunk_metadata_reconstructed(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
    ) -> None:
        texts = [
            "Important document content about retrieval",
            "Unrelated text about cooking recipes",
            "Another unrelated topic on gardening",
        ]
        metadatas = [
            {"source": "report.pdf", "page": 7, "chunk_index": 3},
            {"source": "cooking.txt", "page": 1, "chunk_index": 0},
            {"source": "garden.txt", "page": 1, "chunk_index": 0},
        ]
        _seed_collection(chroma_client, collection_name, texts, metadatas)

        collection = chroma_client.get_collection(collection_name)
        retriever = BM25Retriever(collection=collection)
        results = retriever.retrieve("important document", top_k=1)

        assert len(results) == 1
        assert results[0].chunk.source == "report.pdf"
        assert results[0].chunk.page == 7
        assert results[0].chunk.chunk_index == 3
