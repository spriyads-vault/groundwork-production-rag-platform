"""Tests for ThresholdChecker — pure threshold logic, no mocks needed."""

from src.evaluation.models import EvalResult
from src.evaluation.threshold_checker import ThresholdChecker


def _make_eval_result(
    faithfulness: float = 0.90,
    answer_relevancy: float = 0.85,
    context_precision: float = 0.88,
    context_recall: float = 0.82,
) -> EvalResult:
    """Helper to create an EvalResult with configurable scores."""
    return EvalResult(
        faithfulness=faithfulness,
        answer_relevancy=answer_relevancy,
        context_precision=context_precision,
        context_recall=context_recall,
    )


class TestThresholdChecker:
    def test_all_pass_when_above_thresholds(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(_make_eval_result())

        assert result.passed is True
        assert result.failures == []

    def test_faithfulness_fails_when_below_threshold(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(
            _make_eval_result(faithfulness=0.78)
        )

        assert result.passed is False
        assert len(result.failures) == 1
        assert "faithfulness" in result.failures[0]
        assert "0.7800" in result.failures[0]

    def test_relevancy_fails_when_below_threshold(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(
            _make_eval_result(answer_relevancy=0.70)
        )

        assert result.passed is False
        assert len(result.failures) == 1
        assert "answer_relevancy" in result.failures[0]
        assert "0.7000" in result.failures[0]

    def test_both_fail(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(
            _make_eval_result(faithfulness=0.50, answer_relevancy=0.40)
        )

        assert result.passed is False
        assert len(result.failures) == 2

    def test_exact_threshold_passes(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(
            _make_eval_result(faithfulness=0.85, answer_relevancy=0.80)
        )

        assert result.passed is True
        assert result.failures == []

    def test_context_metrics_not_checked(self) -> None:
        checker = ThresholdChecker(
            faithfulness_threshold=0.85,
            relevancy_threshold=0.80,
        )
        result = checker.check(
            _make_eval_result(context_precision=0.10, context_recall=0.10)
        )

        assert result.passed is True
        assert result.failures == []
