"""Tests for DatasetLoader using tmp_path fixtures."""

import json
from pathlib import Path

import pytest
from src.evaluation.dataset_loader import DatasetLoader
from src.evaluation.models import EvalDataset


class TestDatasetLoader:
    def test_loads_valid_dataset(self, tmp_path: Path) -> None:
        data = [
            {
                "question": "What is RAG?",
                "ground_truth_answer": "Retrieval-Augmented Generation.",
                "ground_truth_contexts": ["Context about RAG."],
            }
        ]
        path = tmp_path / "eval_dataset.json"
        path.write_text(json.dumps(data), encoding="utf-8")

        loader = DatasetLoader(path=path)
        items = loader.load()

        assert len(items) == 1
        assert isinstance(items[0], EvalDataset)
        assert items[0].question == "What is RAG?"
        assert items[0].ground_truth_answer == "Retrieval-Augmented Generation."
        assert items[0].ground_truth_contexts == ["Context about RAG."]

    def test_file_not_found_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "nonexistent.json"
        loader = DatasetLoader(path=path)

        with pytest.raises(FileNotFoundError, match="Eval dataset not found"):
            loader.load()

    def test_invalid_json_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.json"
        path.write_text("not valid json{{{", encoding="utf-8")

        loader = DatasetLoader(path=path)

        with pytest.raises(json.JSONDecodeError):
            loader.load()

    def test_non_list_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "obj.json"
        path.write_text('{"key": "value"}', encoding="utf-8")

        loader = DatasetLoader(path=path)

        with pytest.raises(ValueError, match="Expected a JSON array"):
            loader.load()

    def test_empty_list(self, tmp_path: Path) -> None:
        path = tmp_path / "empty.json"
        path.write_text("[]", encoding="utf-8")

        loader = DatasetLoader(path=path)
        items = loader.load()

        assert items == []

    def test_multiple_items(self, tmp_path: Path) -> None:
        data = [
            {
                "question": f"Q{i}",
                "ground_truth_answer": f"A{i}",
                "ground_truth_contexts": [f"C{i}"],
            }
            for i in range(3)
        ]
        path = tmp_path / "multi.json"
        path.write_text(json.dumps(data), encoding="utf-8")

        loader = DatasetLoader(path=path)
        items = loader.load()

        assert len(items) == 3
        for i, item in enumerate(items):
            assert item.question == f"Q{i}"
            assert item.ground_truth_answer == f"A{i}"
            assert item.ground_truth_contexts == [f"C{i}"]
