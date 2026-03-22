"""Threshold checker for evaluation metric scores."""

import logging

from src.evaluation.models import EvalResult, ThresholdResult

logger = logging.getLogger(__name__)


class ThresholdChecker:
    """Checks evaluation scores against configured thresholds."""

    def __init__(
        self,
        faithfulness_threshold: float,
        relevancy_threshold: float,
    ) -> None:
        self._faithfulness_threshold = faithfulness_threshold
        self._relevancy_threshold = relevancy_threshold

    def check(self, result: EvalResult) -> ThresholdResult:
        """Check all gated metrics against their thresholds."""
        failures: list[str] = []

        if result.faithfulness < self._faithfulness_threshold:
            failures.append(
                f"faithfulness: {result.faithfulness:.4f}"
                f" < {self._faithfulness_threshold:.2f}"
            )

        if result.answer_relevancy < self._relevancy_threshold:
            failures.append(
                f"answer_relevancy: {result.answer_relevancy:.4f}"
                f" < {self._relevancy_threshold:.2f}"
            )

        passed = len(failures) == 0

        if passed:
            logger.info("All thresholds passed")
        else:
            logger.warning("Threshold failures: %s", failures)

        return ThresholdResult(passed=passed, failures=failures)
