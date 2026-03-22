"""Citation formatter that parses source citations from raw LLM output."""

import logging
import re

from src.generation.models import Citation, GenerationResult

logger = logging.getLogger(__name__)

_CITATION_PATTERN = re.compile(r"\[Source:\s*(.+?),\s*page\s+(\d+)\]")


class CitationFormatter:
    """Parses [Source: filename, page N] citations from raw answer text."""

    def format(self, raw: str) -> GenerationResult:
        """Parse citations from raw answer text and return a GenerationResult."""
        matches = _CITATION_PATTERN.findall(raw)

        seen: set[tuple[str, int]] = set()
        citations: list[Citation] = []
        for source, page_str in matches:
            key = (source, int(page_str))
            if key not in seen:
                seen.add(key)
                citations.append(Citation(source=source, page=int(page_str)))

        logger.info("Parsed %d unique citations from answer", len(citations))
        return GenerationResult(answer=raw, citations=citations)
