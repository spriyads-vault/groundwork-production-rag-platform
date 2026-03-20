"""Tests for SentenceBoundaryChunker."""

import pytest
import tiktoken
from src.ingestion.chunker import SentenceBoundaryChunker
from src.ingestion.models import Document


@pytest.fixture()
def chunker() -> SentenceBoundaryChunker:
    return SentenceBoundaryChunker(chunk_size=512, overlap=50)


@pytest.fixture()
def encoder() -> tiktoken.Encoding:
    return tiktoken.get_encoding("cl100k_base")


class TestSentenceBoundaryChunker:
    def test_empty_input_returns_empty(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        result = chunker.chunk([])
        assert result == []

    def test_empty_document_returns_empty(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        doc = Document(content="", metadata={"source": "empty.txt", "page": 1})
        result = chunker.chunk([doc])
        assert result == []

    def test_short_document_single_chunk(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        doc = Document(
            content="This is a short sentence. It has few tokens.",
            metadata={"source": "short.txt", "page": 1},
        )
        result = chunker.chunk([doc])
        assert len(result) == 1
        assert "This is a short sentence" in result[0].text

    def test_chunk_token_count_within_limit(
        self,
        chunker: SentenceBoundaryChunker,
        encoder: tiktoken.Encoding,
    ) -> None:
        sentences = [f"This is sentence number {i}. " for i in range(200)]
        doc = Document(
            content=" ".join(sentences),
            metadata={"source": "long.txt", "page": 1},
        )

        chunks = chunker.chunk([doc])

        for chunk in chunks:
            token_count = len(encoder.encode(chunk.text))
            assert token_count <= 512, (
                f"Chunk has {token_count} tokens, exceeds 512"
            )

    def test_no_mid_sentence_split(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        sentences = [f"Sentence {i} is here." for i in range(200)]
        doc = Document(
            content=" ".join(sentences),
            metadata={"source": "test.txt", "page": 1},
        )

        chunks = chunker.chunk([doc])

        for chunk in chunks:
            assert chunk.text.rstrip().endswith(".")

    def test_overlap_between_consecutive_chunks(
        self,
        chunker: SentenceBoundaryChunker,
    ) -> None:
        sentences = [f"Sentence number {i} is a test." for i in range(200)]
        doc = Document(
            content=" ".join(sentences),
            metadata={"source": "overlap.txt", "page": 1},
        )

        chunks = chunker.chunk([doc])
        assert len(chunks) > 1

        for i in range(len(chunks) - 1):
            current_sentences = set(chunks[i].text.split(". "))
            next_sentences = set(chunks[i + 1].text.split(". "))
            overlap = current_sentences & next_sentences
            assert len(overlap) > 0, (
                f"No overlap between chunk {i} and {i+1}"
            )

    def test_metadata_preserved(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        doc = Document(
            content="First sentence. Second sentence.",
            metadata={"source": "meta.txt", "page": 3},
        )

        chunks = chunker.chunk([doc])

        assert len(chunks) >= 1
        assert chunks[0].source == "meta.txt"
        assert chunks[0].page == 3
        assert chunks[0].chunk_index == 0

    def test_chunk_index_sequential(
        self, chunker: SentenceBoundaryChunker
    ) -> None:
        sentences = [f"Sentence {i} is here." for i in range(200)]
        doc = Document(
            content=" ".join(sentences),
            metadata={"source": "seq.txt", "page": 1},
        )

        chunks = chunker.chunk([doc])

        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i
