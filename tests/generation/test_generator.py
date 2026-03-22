"""Tests for Generator orchestrator with mocked dependencies."""

from unittest.mock import MagicMock

from src.generation.citation_formatter import CitationFormatter
from src.generation.claude_client import ClaudeClient
from src.generation.generator import Generator
from src.generation.models import Citation, GenerationResult
from src.generation.prompt_builder import PromptBuilder
from src.ingestion.models import Chunk
from src.retrieval.models import ScoredChunk


def _make_scored_chunk(
    text: str,
    source: str = "doc.txt",
    page: int = 1,
    chunk_index: int = 0,
    score: float = 0.9,
) -> ScoredChunk:
    """Helper to create a ScoredChunk for testing."""
    chunk = Chunk(
        text=text,
        metadata={"source": source, "page": page, "chunk_index": chunk_index},
    )
    return ScoredChunk(chunk=chunk, score=score)


class TestGenerator:
    def test_calls_all_three_components_in_sequence(self) -> None:
        mock_builder = MagicMock(spec=PromptBuilder)
        mock_client = MagicMock(spec=ClaudeClient)
        mock_formatter = MagicMock(spec=CitationFormatter)

        mock_builder.build.return_value = "the prompt"
        mock_client.complete.return_value = "raw answer"
        expected = GenerationResult(answer="raw answer", citations=[])
        mock_formatter.format.return_value = expected

        chunks = [_make_scored_chunk("text")]
        generator = Generator(mock_builder, mock_client, mock_formatter)
        generator.generate("query", chunks)

        mock_builder.build.assert_called_once_with("query", chunks)
        mock_client.complete.assert_called_once_with("the prompt")
        mock_formatter.format.assert_called_once_with("raw answer")

    def test_data_flows_between_components(self) -> None:
        mock_builder = MagicMock(spec=PromptBuilder)
        mock_client = MagicMock(spec=ClaudeClient)
        mock_formatter = MagicMock(spec=CitationFormatter)

        mock_builder.build.return_value = "built prompt"
        mock_client.complete.return_value = "answer [Source: f.pdf, page 1]"
        citation = Citation(source="f.pdf", page=1)
        expected = GenerationResult(
            answer="answer [Source: f.pdf, page 1]", citations=[citation]
        )
        mock_formatter.format.return_value = expected

        chunks = [_make_scored_chunk("chunk text")]
        generator = Generator(mock_builder, mock_client, mock_formatter)
        result = generator.generate("question", chunks)

        assert result == expected

    def test_returns_generation_result(self) -> None:
        mock_builder = MagicMock(spec=PromptBuilder)
        mock_client = MagicMock(spec=ClaudeClient)
        mock_formatter = MagicMock(spec=CitationFormatter)

        mock_builder.build.return_value = "prompt"
        mock_client.complete.return_value = "answer"
        expected = GenerationResult(answer="answer", citations=[])
        mock_formatter.format.return_value = expected

        generator = Generator(mock_builder, mock_client, mock_formatter)
        result = generator.generate("q", [])

        assert isinstance(result, GenerationResult)
        assert result.answer == "answer"
        assert result.citations == []
