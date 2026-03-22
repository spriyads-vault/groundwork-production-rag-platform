"""Tests for RAGASEvaluator with mocked pipeline and RAGAS."""

from unittest.mock import MagicMock, patch

from src.evaluation.evaluator import RAGASEvaluator
from src.evaluation.models import EvalDataset, EvalResult
from src.generation.generator import Generator
from src.generation.models import GenerationResult
from src.ingestion.models import Chunk
from src.reranking.base import BaseReranker
from src.retrieval.hybrid import HybridRetriever
from src.retrieval.models import ScoredChunk


def _make_scored_chunk(
    text: str,
    source: str = "doc.txt",
    page: int = 1,
    chunk_index: int = 0,
    score: float = 0.9,
) -> ScoredChunk:
    """Helper to create a ScoredChunk for testing."""
    chunk = Chunk(
        text=text,
        metadata={"source": source, "page": page, "chunk_index": chunk_index},
    )
    return ScoredChunk(chunk=chunk, score=score)


def _make_eval_item(
    question: str = "What is RAG?",
    answer: str = "Retrieval-Augmented Generation.",
    contexts: list[str] | None = None,
) -> EvalDataset:
    """Helper to create an EvalDataset item for testing."""
    return EvalDataset(
        question=question,
        ground_truth_answer=answer,
        ground_truth_contexts=contexts or ["Context about RAG."],
    )


def _make_mock_pipeline(
    chunks: list[ScoredChunk] | None = None,
    gen_result: GenerationResult | None = None,
) -> tuple[MagicMock, MagicMock, MagicMock]:
    """Create mocked retriever, reranker, and generator."""
    mock_retriever = MagicMock(spec=HybridRetriever)
    mock_reranker = MagicMock(spec=BaseReranker)
    mock_generator = MagicMock(spec=Generator)

    default_chunks = chunks or [_make_scored_chunk("chunk text")]
    mock_retriever.retrieve.return_value = default_chunks
    mock_reranker.rerank.return_value = default_chunks
    mock_generator.generate.return_value = gen_result or GenerationResult(
        answer="Generated answer.", citations=[]
    )

    return mock_retriever, mock_reranker, mock_generator


MOCK_SCORES = {
    "faithfulness": 0.90,
    "answer_relevancy": 0.85,
    "context_precision": 0.88,
    "context_recall": 0.82,
}


class TestRAGASEvaluator:
    @patch("src.evaluation.evaluator.ragas_evaluate")
    @patch("src.evaluation.evaluator.Dataset")
    def test_runs_pipeline_for_each_item(
        self, mock_dataset_cls: MagicMock, mock_ragas_eval: MagicMock
    ) -> None:
        mock_ragas_eval.return_value = MOCK_SCORES
        retriever, reranker, generator = _make_mock_pipeline()

        evaluator = RAGASEvaluator(
            retriever=retriever,
            reranker=reranker,
            generator=generator,
        )
        items = [_make_eval_item("Q1"), _make_eval_item("Q2")]
        evaluator.evaluate(items)

        assert retriever.retrieve.call_count == 2
        assert reranker.rerank.call_count == 2
        assert generator.generate.call_count == 2

    @patch("src.evaluation.evaluator.ragas_evaluate")
    @patch("src.evaluation.evaluator.Dataset")
    def test_contexts_extracted_from_reranked_chunks(
        self, mock_dataset_cls: MagicMock, mock_ragas_eval: MagicMock
    ) -> None:
        mock_ragas_eval.return_value = MOCK_SCORES
        chunks = [
            _make_scored_chunk("first chunk"),
            _make_scored_chunk("second chunk"),
        ]
        retriever, reranker, generator = _make_mock_pipeline(chunks=chunks)

        evaluator = RAGASEvaluator(
            retriever=retriever,
            reranker=reranker,
            generator=generator,
        )
        evaluator.evaluate([_make_eval_item()])

        call_args = mock_dataset_cls.from_dict.call_args[0][0]
        assert call_args["contexts"] == [["first chunk", "second chunk"]]

    @patch("src.evaluation.evaluator.ragas_evaluate")
    @patch("src.evaluation.evaluator.Dataset")
    def test_returns_eval_result_with_all_scores(
        self, mock_dataset_cls: MagicMock, mock_ragas_eval: MagicMock
    ) -> None:
        mock_ragas_eval.return_value = MOCK_SCORES
        retriever, reranker, generator = _make_mock_pipeline()

        evaluator = RAGASEvaluator(
            retriever=retriever,
            reranker=reranker,
            generator=generator,
        )
        result = evaluator.evaluate([_make_eval_item()])

        assert isinstance(result, EvalResult)
        assert result.faithfulness == 0.90
        assert result.answer_relevancy == 0.85
        assert result.context_precision == 0.88
        assert result.context_recall == 0.82

    @patch("src.evaluation.evaluator.ragas_evaluate")
    @patch("src.evaluation.evaluator.Dataset")
    def test_dataset_built_with_correct_keys(
        self, mock_dataset_cls: MagicMock, mock_ragas_eval: MagicMock
    ) -> None:
        mock_ragas_eval.return_value = MOCK_SCORES
        gen_result = GenerationResult(answer="The answer.", citations=[])
        retriever, reranker, generator = _make_mock_pipeline(
            gen_result=gen_result
        )

        evaluator = RAGASEvaluator(
            retriever=retriever,
            reranker=reranker,
            generator=generator,
        )
        item = _make_eval_item(
            question="My question",
            answer="Ground truth answer",
            contexts=["Ground truth context"],
        )
        evaluator.evaluate([item])

        mock_dataset_cls.from_dict.assert_called_once()
        call_args = mock_dataset_cls.from_dict.call_args[0][0]
        assert call_args["question"] == ["My question"]
        assert call_args["answer"] == ["The answer."]
        assert call_args["ground_truth"] == ["Ground truth answer"]
        assert "contexts" in call_args
