"""Generator orchestrator wiring prompt building, LLM, and citations."""

import logging

from src.generation.citation_formatter import CitationFormatter
from src.generation.claude_client import ClaudeClient
from src.generation.models import GenerationResult
from src.generation.prompt_builder import PromptBuilder
from src.retrieval.models import ScoredChunk

logger = logging.getLogger(__name__)


class Generator:
    """Orchestrates the generation pipeline end to end."""

    def __init__(
        self,
        prompt_builder: PromptBuilder,
        claude_client: ClaudeClient,
        citation_formatter: CitationFormatter,
    ) -> None:
        self._prompt_builder = prompt_builder
        self._claude_client = claude_client
        self._citation_formatter = citation_formatter

    def generate(
        self, query: str, chunks: list[ScoredChunk]
    ) -> GenerationResult:
        """Generate a cited answer from the query and reranked chunks."""
        prompt = self._prompt_builder.build(query, chunks)
        raw_answer = self._claude_client.complete(prompt)
        result = self._citation_formatter.format(raw_answer)
        logger.info(
            "Generated answer with %d citations", len(result.citations)
        )
        return result
