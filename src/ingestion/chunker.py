"""Sentence-boundary-aware text chunking with token counting."""

import logging
from typing import Protocol

import tiktoken
from nltk.tokenize import sent_tokenize

from src.ingestion.models import Chunk, Document

logger = logging.getLogger(__name__)


class Chunker(Protocol):
    """Protocol for splitting documents into chunks."""

    def chunk(self, documents: list[Document]) -> list[Chunk]: ...


class SentenceBoundaryChunker:
    """Splits text at sentence boundaries respecting token limits."""

    def __init__(self, chunk_size: int = 512, overlap: int = 50) -> None:
        self._chunk_size = chunk_size
        self._overlap = overlap
        self._encoder = tiktoken.get_encoding("cl100k_base")

    def chunk(self, documents: list[Document]) -> list[Chunk]:
        """Split all documents into chunks."""
        chunks: list[Chunk] = []
        for doc in documents:
            doc_chunks = self._chunk_document(doc)
            chunks.extend(doc_chunks)
        logger.info("Created %d chunks from %d documents", len(chunks), len(documents))
        return chunks

    def _chunk_document(self, document: Document) -> list[Chunk]:
        """Split a single document into sentence-boundary-aligned chunks."""
        sentences = sent_tokenize(document.content)
        if not sentences:
            return []

        sentence_tokens = [
            len(self._encoder.encode(s)) for s in sentences
        ]
        chunks: list[Chunk] = []
        start_idx = 0

        while start_idx < len(sentences):
            end_idx = start_idx
            current_tokens = 0

            while end_idx < len(sentences):
                if current_tokens + sentence_tokens[end_idx] > self._chunk_size:
                    break
                current_tokens += sentence_tokens[end_idx]
                end_idx += 1

            if end_idx == start_idx:
                end_idx = start_idx + 1

            chunk_text = " ".join(sentences[start_idx:end_idx])
            chunks.append(
                Chunk(
                    text=chunk_text,
                    metadata={
                        "source": document.source,
                        "page": document.page,
                        "chunk_index": len(chunks),
                    },
                )
            )

            start_idx = self._find_overlap_start(
                end_idx, sentence_tokens
            )

        return chunks

    def _find_overlap_start(
        self, end_idx: int, sentence_tokens: list[int]
    ) -> int:
        """Find the start index for the next chunk to achieve overlap."""
        if end_idx >= len(sentence_tokens):
            return end_idx

        overlap_tokens = 0
        overlap_start = end_idx
        for i in range(end_idx - 1, -1, -1):
            if overlap_tokens + sentence_tokens[i] > self._overlap:
                break
            overlap_tokens += sentence_tokens[i]
            overlap_start = i

        if overlap_start == end_idx:
            return end_idx

        return overlap_start

    def _count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken cl100k_base."""
        return len(self._encoder.encode(text))
