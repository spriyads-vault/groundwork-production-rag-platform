"""Tests for evaluation pipeline data models."""

import pytest
from src.evaluation.models import EvalDataset, EvalResult, ThresholdResult


class TestEvalDataset:
    def test_fields(self) -> None:
        item = EvalDataset(
            question="What is RAG?",
            ground_truth_answer="Retrieval-Augmented Generation.",
            ground_truth_contexts=["RAG combines retrieval and generation."],
        )

        assert item.question == "What is RAG?"
        assert item.ground_truth_answer == "Retrieval-Augmented Generation."
        assert item.ground_truth_contexts == [
            "RAG combines retrieval and generation."
        ]

    def test_default_empty_contexts(self) -> None:
        item = EvalDataset(
            question="q", ground_truth_answer="a"
        )

        assert item.ground_truth_contexts == []

    def test_frozen(self) -> None:
        item = EvalDataset(question="q", ground_truth_answer="a")

        with pytest.raises(AttributeError):
            item.question = "changed"  # type: ignore[misc]


class TestEvalResult:
    def test_fields(self) -> None:
        result = EvalResult(
            faithfulness=0.9,
            answer_relevancy=0.85,
            context_precision=0.88,
            context_recall=0.82,
        )

        assert result.faithfulness == 0.9
        assert result.answer_relevancy == 0.85
        assert result.context_precision == 0.88
        assert result.context_recall == 0.82

    def test_frozen(self) -> None:
        result = EvalResult(
            faithfulness=0.9,
            answer_relevancy=0.85,
            context_precision=0.88,
            context_recall=0.82,
        )

        with pytest.raises(AttributeError):
            result.faithfulness = 0.0  # type: ignore[misc]


class TestThresholdResult:
    def test_fields(self) -> None:
        result = ThresholdResult(
            passed=False, failures=["faithfulness: 0.7000 < 0.85"]
        )

        assert result.passed is False
        assert result.failures == ["faithfulness: 0.7000 < 0.85"]

    def test_default_empty_failures(self) -> None:
        result = ThresholdResult(passed=True)

        assert result.failures == []

    def test_frozen(self) -> None:
        result = ThresholdResult(passed=True)

        with pytest.raises(AttributeError):
            result.passed = False  # type: ignore[misc]
