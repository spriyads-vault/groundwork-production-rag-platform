"""Tests for PromptBuilder."""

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


class TestPromptBuilder:
    def test_prompt_contains_citation_instruction(self) -> None:
        builder = PromptBuilder()
        chunks = [_make_scored_chunk("Some text.")]

        prompt = builder.build("What is X?", chunks)

        assert "[Source: filename, page N]" in prompt

    def test_prompt_contains_only_context_instruction(self) -> None:
        builder = PromptBuilder()
        chunks = [_make_scored_chunk("Some text.")]

        prompt = builder.build("What is X?", chunks)

        assert "ONLY the provided context" in prompt

    def test_prompt_contains_refusal_instruction(self) -> None:
        builder = PromptBuilder()
        chunks = [_make_scored_chunk("Some text.")]

        prompt = builder.build("What is X?", chunks)

        assert "I don't have information about this" in prompt

    def test_chunk_formatted_with_source_and_page(self) -> None:
        builder = PromptBuilder()
        chunks = [_make_scored_chunk("The answer is 42.", source="guide.pdf", page=7)]

        prompt = builder.build("question?", chunks)

        assert "[Source: guide.pdf, page 7]" in prompt
        assert "The answer is 42." in prompt

    def test_query_appears_at_end(self) -> None:
        builder = PromptBuilder()
        chunks = [_make_scored_chunk("text")]

        prompt = builder.build("What is Python?", chunks)

        assert prompt.endswith("Question: What is Python?")

    def test_empty_chunks_produces_valid_prompt(self) -> None:
        builder = PromptBuilder()

        prompt = builder.build("What is X?", [])

        assert "Question: What is X?" in prompt
        assert "Context:" not in prompt

    def test_multiple_chunks_all_included(self) -> None:
        builder = PromptBuilder()
        chunks = [
            _make_scored_chunk("First chunk.", source="a.pdf", page=1),
            _make_scored_chunk("Second chunk.", source="b.md", page=3),
            _make_scored_chunk("Third chunk.", source="c.txt", page=5),
        ]

        prompt = builder.build("query", chunks)

        assert "[Source: a.pdf, page 1]" in prompt
        assert "First chunk." in prompt
        assert "[Source: b.md, page 3]" in prompt
        assert "Second chunk." in prompt
        assert "[Source: c.txt, page 5]" in prompt
        assert "Third chunk." in prompt
