"""Prompt builder that formats reranked chunks into a structured prompt."""

import logging

from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using ONLY the "
    "provided context. Follow these rules strictly:\n"
    "1. Answer using ONLY the provided context chunks below.\n"
    "2. Cite every claim using the format [Source: filename, page N].\n"
    "3. If no relevant context is found, say exactly "
    '"I don\'t have information about this" — never answer from your '
    "own knowledge.\n"
)


class PromptBuilder:
    """Constructs a structured prompt from reranked chunks and a user query."""

    def build(self, query: str, chunks: list[ScoredChunk]) -> str:
        """Build a complete prompt string from the query and context chunks."""
        parts: list[str] = [_SYSTEM_PROMPT]

        if chunks:
            parts.append("Context:\n")
            for chunk in chunks:
                source = chunk.chunk.source
                page = chunk.chunk.page
                text = chunk.chunk.text
                parts.append(f"[Source: {source}, page {page}]\n{text}\n")

        parts.append(f"Question: {query}")

        logger.info("Built prompt with %d context chunks", len(chunks))
        return "\n".join(parts)
