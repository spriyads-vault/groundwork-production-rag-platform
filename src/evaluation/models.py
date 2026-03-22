"""Data models for the evaluation pipeline."""

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EvalDataset:
    """A single evaluation example with question, ground truth, and contexts."""

    question: str
    ground_truth_answer: str
    ground_truth_contexts: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class EvalResult:
    """Aggregated scores from a RAGAS evaluation run."""

    faithfulness: float
    answer_relevancy: float
    context_precision: float
    context_recall: float


@dataclass(frozen=True)
class ThresholdResult:
    """Result of checking evaluation scores against configured thresholds."""

    passed: bool
    failures: list[str] = field(default_factory=list)
