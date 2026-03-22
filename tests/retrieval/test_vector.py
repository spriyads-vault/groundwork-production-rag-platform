"""Tests for VectorRetriever using in-memory ChromaDB and real embedder."""

import uuid

import chromadb
import pytest
from sentence_transformers import SentenceTransformer
from src.ingestion.embedder import SentenceTransformerEmbedder
from src.retrieval.vector import VectorRetriever


@pytest.fixture()
def collection_name() -> str:
    return f"test_{uuid.uuid4().hex[:8]}"


@pytest.fixture()
def chroma_client() -> chromadb.ClientAPI:
    return chromadb.Client()


@pytest.fixture()
def embedder() -> SentenceTransformerEmbedder:
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return SentenceTransformerEmbedder(model=model)


def _seed_collection_with_embeddings(
    client: chromadb.ClientAPI,
    name: str,
    texts: list[str],
    metadatas: list[dict[str, str | int]],
    embedder: SentenceTransformerEmbedder,
) -> None:
    """Populate a ChromaDB collection with texts and real embeddings."""
    collection = client.get_or_create_collection(
        name=name, metadata={"hnsw:space": "cosine"}
    )
    ids = [f"doc_{i}" for i in range(len(texts))]
    embeddings = embedder.embed(texts)
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


class TestVectorRetriever:
    def test_relevant_query_returns_matching_chunks(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
        embedder: SentenceTransformerEmbedder,
    ) -> None:
        texts = [
            "Python is a programming language",
            "Cats are fluffy animals",
            "Python web frameworks include Django",
        ]
        metadatas = [
            {"source": "lang.txt", "page": 1, "chunk_index": 0},
            {"source": "animals.txt", "page": 1, "chunk_index": 0},
            {"source": "lang.txt", "page": 2, "chunk_index": 0},
        ]
        _seed_collection_with_embeddings(
            chroma_client, collection_name, texts, metadatas, embedder
        )

        collection = chroma_client.get_collection(collection_name)
        retriever = VectorRetriever(
            collection=collection, embedder=embedder
        )
        results = retriever.retrieve("Python programming", top_k=2)

        assert len(results) == 2
        result_texts = [r.chunk.text for r in results]
        assert "Python is a programming language" in result_texts

    def test_scores_in_zero_one_range(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
        embedder: SentenceTransformerEmbedder,
    ) -> None:
        texts = [
            "Machine learning algorithms",
            "Deep learning neural networks",
        ]
        metadatas = [
            {"source": "ml.txt", "page": 1, "chunk_index": i}
            for i in range(2)
        ]
        _seed_collection_with_embeddings(
            chroma_client, collection_name, texts, metadatas, embedder
        )

        collection = chroma_client.get_collection(collection_name)
        retriever = VectorRetriever(
            collection=collection, embedder=embedder
        )
        results = retriever.retrieve("learning", top_k=5)

        for r in results:
            assert 0.0 <= r.score <= 1.0

    def test_top_k_is_respected(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
        embedder: SentenceTransformerEmbedder,
    ) -> None:
        texts = [f"Document number {i} about testing" for i in range(10)]
        metadatas = [
            {"source": "bulk.txt", "page": 1, "chunk_index": i}
            for i in range(10)
        ]
        _seed_collection_with_embeddings(
            chroma_client, collection_name, texts, metadatas, embedder
        )

        collection = chroma_client.get_collection(collection_name)
        retriever = VectorRetriever(
            collection=collection, embedder=embedder
        )
        results = retriever.retrieve("testing", top_k=3)

        assert len(results) <= 3

    def test_empty_collection_returns_empty_list(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
        embedder: SentenceTransformerEmbedder,
    ) -> None:
        collection = chroma_client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )
        retriever = VectorRetriever(
            collection=collection, embedder=embedder
        )
        results = retriever.retrieve("anything", top_k=5)

        assert results == []

    def test_chunk_metadata_reconstructed(
        self,
        chroma_client: chromadb.ClientAPI,
        collection_name: str,
        embedder: SentenceTransformerEmbedder,
    ) -> None:
        texts = ["Important document about RAG pipelines"]
        metadatas = [
            {"source": "rag.pdf", "page": 5, "chunk_index": 2}
        ]
        _seed_collection_with_embeddings(
            chroma_client, collection_name, texts, metadatas, embedder
        )

        collection = chroma_client.get_collection(collection_name)
        retriever = VectorRetriever(
            collection=collection, embedder=embedder
        )
        results = retriever.retrieve("RAG pipeline", top_k=1)

        assert len(results) == 1
        assert results[0].chunk.source == "rag.pdf"
        assert results[0].chunk.page == 5
        assert results[0].chunk.chunk_index == 2
