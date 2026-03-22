"""Tests for CitationFormatter."""

from src.generation.citation_formatter import CitationFormatter
from src.generation.models import Citation


class TestCitationFormatter:
    def test_single_citation_parsed(self) -> None:
        formatter = CitationFormatter()
        raw = "Python is great [Source: guide.pdf, page 3]."

        result = formatter.format(raw)

        assert len(result.citations) == 1
        assert result.citations[0] == Citation(source="guide.pdf", page=3)

    def test_multiple_citations_parsed(self) -> None:
        formatter = CitationFormatter()
        raw = (
            "Claim one [Source: report.pdf, page 1]. "
            "Claim two [Source: notes.md, page 5]."
        )

        result = formatter.format(raw)

        assert len(result.citations) == 2
        assert Citation(source="report.pdf", page=1) in result.citations
        assert Citation(source="notes.md", page=5) in result.citations

    def test_duplicate_citations_deduplicated(self) -> None:
        formatter = CitationFormatter()
        raw = (
            "First [Source: doc.pdf, page 2]. "
            "Second [Source: doc.pdf, page 2]."
        )

        result = formatter.format(raw)

        assert len(result.citations) == 1
        assert result.citations[0] == Citation(source="doc.pdf", page=2)

    def test_no_citations_returns_empty_list(self) -> None:
        formatter = CitationFormatter()
        raw = "This answer has no citations at all."

        result = formatter.format(raw)

        assert result.citations == []

    def test_answer_contains_full_raw_text(self) -> None:
        formatter = CitationFormatter()
        raw = "The full answer text [Source: file.pdf, page 1] is preserved."

        result = formatter.format(raw)

        assert result.answer == raw

    def test_filename_with_extension(self) -> None:
        formatter = CitationFormatter()
        raw = "Info [Source: report.pdf, page 10]."

        result = formatter.format(raw)

        assert result.citations[0].source == "report.pdf"

    def test_filename_with_spaces(self) -> None:
        formatter = CitationFormatter()
        raw = "Data [Source: my document.pdf, page 4]."

        result = formatter.format(raw)

        assert result.citations[0].source == "my document.pdf"

    def test_various_filename_formats(self) -> None:
        formatter = CitationFormatter()
        raw = (
            "A [Source: notes.md, page 1]. "
            "B [Source: data_file.txt, page 2]. "
            "C [Source: report-v2.pdf, page 3]."
        )

        result = formatter.format(raw)

        assert len(result.citations) == 3
        sources = {c.source for c in result.citations}
        assert sources == {"notes.md", "data_file.txt", "report-v2.pdf"}
