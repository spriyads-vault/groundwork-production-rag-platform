"""Loader for evaluation datasets from JSON files."""

import json
import logging
from pathlib import Path

from src.evaluation.models import EvalDataset

logger = logging.getLogger(__name__)


class DatasetLoader:
    """Loads evaluation datasets from JSON files on disk."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> list[EvalDataset]:
        """Load and parse the evaluation dataset from the configured JSON file."""
        if not self._path.exists():
            raise FileNotFoundError(
                f"Eval dataset not found: {self._path}"
            )

        raw = self._path.read_text(encoding="utf-8")
        data = json.loads(raw)

        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array, got {type(data).__name__}"
            )

        items = [
            EvalDataset(
                question=item["question"],
                ground_truth_answer=item["ground_truth_answer"],
                ground_truth_contexts=item["ground_truth_contexts"],
            )
            for item in data
        ]

        logger.info(
            "Loaded %d eval examples from %s", len(items), self._path
        )
        return items
