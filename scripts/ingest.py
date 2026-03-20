"""CLI tool for running the document ingestion pipeline."""

import argparse
import logging
import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer
from src.config import Settings
from src.ingestion.chunker import SentenceBoundaryChunker
from src.ingestion.embedder import SentenceTransformerEmbedder
from src.ingestion.indexer import ChromaIndexer
from src.ingestion.loader import FileDocumentLoader
from src.ingestion.pipeline import IngestionPipeline


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Ingest documents into the RAG vector store"
    )
    parser.add_argument(
        "--source",
        type=Path,
        required=True,
        help="Path to source directory containing documents",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Build dependencies and run the ingestion pipeline."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logger = logging.getLogger(__name__)

    args = parse_args(argv)
    settings = Settings()

    source_dir: Path = args.source
    if not source_dir.is_dir():
        logger.error("Source directory does not exist: %s", source_dir)
        sys.exit(1)

    model = SentenceTransformer(settings.embedding_model)
    client = chromadb.PersistentClient(
        path=str(settings.chroma_persist_directory)
    )

    pipeline = IngestionPipeline(
        loader=FileDocumentLoader(),
        chunker=SentenceBoundaryChunker(
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        ),
        embedder=SentenceTransformerEmbedder(model=model),
        indexer=ChromaIndexer(
            client=client,
            collection_name=settings.chroma_collection_name,
        ),
    )

    result = pipeline.run(source_dir)
    logger.info(
        "Done: %d documents, %d chunks indexed",
        result.documents_loaded,
        result.chunks_indexed,
    )


if __name__ == "__main__":
    main()
