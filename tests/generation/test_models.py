"""Tests for generation layer data models."""

import pytest
from src.generation.models import Citation, GenerationResult


class TestCitation:
    def test_fields(self) -> None:
        citation = Citation(source="report.pdf", page=3)

        assert citation.source == "report.pdf"
        assert citation.page == 3

    def test_frozen(self) -> None:
        citation = Citation(source="report.pdf", page=3)

        with pytest.raises(AttributeError):
            citation.source = "other.pdf"  # type: ignore[misc]


class TestGenerationResult:
    def test_fields(self) -> None:
        citation = Citation(source="doc.txt", page=1)
        result = GenerationResult(answer="The answer.", citations=[citation])

        assert result.answer == "The answer."
        assert result.citations == [citation]

    def test_default_empty_citations(self) -> None:
        result = GenerationResult(answer="No citations here.")

        assert result.citations == []

    def test_frozen(self) -> None:
        result = GenerationResult(answer="text")

        with pytest.raises(AttributeError):
            result.answer = "changed"  # type: ignore[misc]
