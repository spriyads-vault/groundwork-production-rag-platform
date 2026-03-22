"""RAGAS-based evaluator for the RAG pipeline."""

import logging

from datasets import Dataset
from ragas import evaluate as ragas_evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from src.evaluation.models import EvalDataset, EvalResult
from src.generation.generator import Generator
from src.reranking.base import BaseReranker
from src.retrieval.hybrid import HybridRetriever

logger = logging.getLogger(__name__)


class RAGASEvaluator:
    """Evaluates RAG pipeline quality using RAGAS metrics."""

    def __init__(
        self,
        retriever: HybridRetriever,
        reranker: BaseReranker,
        generator: Generator,
        reranker_top_n: int = 5,
    ) -> None:
        self._retriever = retriever
        self._reranker = reranker
        self._generator = generator
        self._reranker_top_n = reranker_top_n

    def evaluate(self, items: list[EvalDataset]) -> EvalResult:
        """Run the full RAG pipeline on each item and compute RAGAS scores."""
        questions, answers, contexts, ground_truths = self._run_pipeline(
            items
        )
        dataset = self._build_dataset(
            questions, answers, contexts, ground_truths
        )
        scores: dict[str, float] = ragas_evaluate(  # type: ignore[assignment]
            dataset,
            metrics=[
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
            ],
        )
        logger.info("RAGAS evaluation complete")
        return EvalResult(
            faithfulness=float(scores["faithfulness"]),
            answer_relevancy=float(scores["answer_relevancy"]),
            context_precision=float(scores["context_precision"]),
            context_recall=float(scores["context_recall"]),
        )

    def _run_pipeline(
        self, items: list[EvalDataset]
    ) -> tuple[list[str], list[str], list[list[str]], list[str]]:
        """Run retrieve → rerank → generate for each eval item."""
        questions: list[str] = []
        answers: list[str] = []
        contexts: list[list[str]] = []
        ground_truths: list[str] = []

        for item in items:
            chunks = self._retriever.retrieve(item.question)
            reranked = self._reranker.rerank(
                item.question, chunks, self._reranker_top_n
            )
            result = self._generator.generate(item.question, reranked)

            questions.append(item.question)
            answers.append(result.answer)
            contexts.append([sc.chunk.text for sc in reranked])
            ground_truths.append(item.ground_truth_answer)

            logger.info("Processed eval item: %s", item.question[:50])

        return questions, answers, contexts, ground_truths

    def _build_dataset(
        self,
        questions: list[str],
        answers: list[str],
        contexts: list[list[str]],
        ground_truths: list[str],
    ) -> Dataset:
        """Convert collected results into a HuggingFace Dataset for RAGAS."""
        return Dataset.from_dict({
            "question": questions,
            "answer": answers,
            "contexts": contexts,
            "ground_truth": ground_truths,
        })
