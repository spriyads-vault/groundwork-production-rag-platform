"""CLI tool for running the RAG evaluation pipeline."""

import logging
import sys
from pathlib import Path

import anthropic
import chromadb
from sentence_transformers import SentenceTransformer
from src.config import Settings
from src.evaluation.dataset_loader import DatasetLoader
from src.evaluation.evaluator import RAGASEvaluator
from src.evaluation.models import EvalResult
from src.evaluation.threshold_checker import ThresholdChecker
from src.generation.citation_formatter import CitationFormatter
from src.generation.claude_client import ClaudeClient
from src.generation.generator import Generator
from src.generation.prompt_builder import PromptBuilder
from src.ingestion.embedder import SentenceTransformerEmbedder
from src.reranking.cross_encoder import CrossEncoderReranker
from src.retrieval.bm25 import BM25Retriever
from src.retrieval.fusion import RRFFusion
from src.retrieval.hybrid import HybridRetriever
from src.retrieval.vector import VectorRetriever


def _build_dependencies(
    settings: Settings,
) -> tuple[HybridRetriever, CrossEncoderReranker, Generator]:
    """Construct all pipeline components from settings."""
    model = SentenceTransformer(settings.embedding_model)
    client = chromadb.PersistentClient(
        path=str(settings.chroma_persist_directory)
    )
    collection = client.get_or_create_collection(
        name=settings.chroma_collection_name
    )

    bm25_retriever = BM25Retriever(collection=collection)
    vector_retriever = VectorRetriever(
        collection=collection,
        embedder=SentenceTransformerEmbedder(model=model),
    )
    fusion = RRFFusion(k=settings.rrf_k)
    retriever = HybridRetriever(
        bm25_retriever=bm25_retriever,
        vector_retriever=vector_retriever,
        fusion=fusion,
        default_top_k=settings.retrieval_top_k,
    )

    reranker = CrossEncoderReranker(model_name=settings.reranker_model)

    anthropic_client = anthropic.Anthropic()
    generator = Generator(
        prompt_builder=PromptBuilder(),
        claude_client=ClaudeClient(client=anthropic_client),
        citation_formatter=CitationFormatter(),
    )

    return retriever, reranker, generator


def _print_results_table(
    logger: logging.Logger,
    result: EvalResult,
    settings: Settings,
) -> None:
    """Log evaluation results as a formatted table."""
    logger.info("=" * 60)
    logger.info("Evaluation Results")
    logger.info("=" * 60)
    logger.info(
        "%-25s  %-8s  %-10s  %-6s",
        "Metric", "Score", "Threshold", "Status",
    )
    logger.info("-" * 60)

    rows: list[tuple[str, float, float | None]] = [
        ("faithfulness", result.faithfulness,
         settings.eval_faithfulness_threshold),
        ("answer_relevancy", result.answer_relevancy,
         settings.eval_relevancy_threshold),
        ("context_precision", result.context_precision, None),
        ("context_recall", result.context_recall, None),
    ]
    for name, score, threshold in rows:
        if threshold is not None:
            status = "PASS" if score >= threshold else "FAIL"
            logger.info(
                "%-25s  %.4f    %.2f        %s",
                name, score, threshold, status,
            )
        else:
            logger.info("%-25s  %.4f    —           —", name, score)

    logger.info("=" * 60)


def main() -> None:
    """Build dependencies, run evaluation, check thresholds, exit."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logger = logging.getLogger(__name__)

    settings = Settings()
    dataset_path = Path("data/eval/eval_dataset.json")

    loader = DatasetLoader(path=dataset_path)
    items = loader.load()

    retriever, reranker, generator = _build_dependencies(settings)
    evaluator = RAGASEvaluator(
        retriever=retriever,
        reranker=reranker,
        generator=generator,
        reranker_top_n=settings.reranker_top_n,
    )

    result = evaluator.evaluate(items)
    _print_results_table(logger, result, settings)

    checker = ThresholdChecker(
        faithfulness_threshold=settings.eval_faithfulness_threshold,
        relevancy_threshold=settings.eval_relevancy_threshold,
    )
    threshold_result = checker.check(result)

    if threshold_result.passed:
        logger.info("Evaluation PASSED — all metrics above thresholds")
        sys.exit(0)
    else:
        for failure in threshold_result.failures:
            logger.error("FAILED: %s", failure)
        sys.exit(1)


if __name__ == "__main__":
    main()
