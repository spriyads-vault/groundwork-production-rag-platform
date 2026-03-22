"""Data models for the generation layer."""

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Citation:
    """A parsed source citation extracted from a generated answer."""

    source: str
    page: int


@dataclass(frozen=True)
class GenerationResult:
    """The result of answer generation, containing the answer and its citations."""

    answer: str
    citations: list[Citation] = field(default_factory=list)
