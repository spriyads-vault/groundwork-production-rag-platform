"""Tests for SentenceTransformerEmbedder."""

import pytest
from sentence_transformers import SentenceTransformer
from src.ingestion.embedder import SentenceTransformerEmbedder


@pytest.fixture(scope="module")
def model() -> SentenceTransformer:
    return SentenceTransformer("all-MiniLM-L6-v2")


@pytest.fixture()
def embedder(model: SentenceTransformer) -> SentenceTransformerEmbedder:
    return SentenceTransformerEmbedder(model=model)


class TestSentenceTransformerEmbedder:
    def test_output_is_list_of_lists(
        self, embedder: SentenceTransformerEmbedder
    ) -> None:
        result = embedder.embed(["Hello world", "Test sentence"])

        assert isinstance(result, list)
        for vec in result:
            assert isinstance(vec, list)
            for val in vec:
                assert isinstance(val, float)

    def test_output_dimension_matches_model(
        self, embedder: SentenceTransformerEmbedder
    ) -> None:
        result = embedder.embed(["Test sentence"])

        assert len(result) == 1
        assert len(result[0]) == 384  # all-MiniLM-L6-v2 outputs 384 dims

    def test_batch_embedding(
        self, embedder: SentenceTransformerEmbedder
    ) -> None:
        texts = ["First text.", "Second text.", "Third text."]
        result = embedder.embed(texts)

        assert len(result) == 3

    def test_empty_input(
        self, embedder: SentenceTransformerEmbedder
    ) -> None:
        result = embedder.embed([])
        assert result == []
