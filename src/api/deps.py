"""Dependency-injection factories for FastAPI route dependencies."""

import functools
import logging

import chromadb
from sentence_transformers import SentenceTransformer

from src.config import Settings
from src.generation.citation_formatter import CitationFormatter
from src.generation.claude_client import ClaudeClient
from src.generation.generator import Generator
from src.generation.prompt_builder import PromptBuilder
from src.ingestion.chunker import SentenceBoundaryChunker
from src.ingestion.embedder import SentenceTransformerEmbedder
from src.ingestion.indexer import ChromaIndexer
from src.ingestion.loader import FileDocumentLoader
from src.ingestion.pipeline import IngestionPipeline
from src.reranking.cross_encoder import CrossEncoderReranker
from src.retrieval.bm25 import BM25Retriever
from src.retrieval.fusion import RRFFusion
from src.retrieval.hybrid import HybridRetriever
from src.retrieval.vector import VectorRetriever

logger = logging.getLogger(__name__)


@functools.lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


@functools.lru_cache
def get_retriever() -> HybridRetriever:
    """Build and cache the hybrid retriever with BM25 + vector search."""
    settings = get_settings()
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
    logger.info("Built HybridRetriever")
    return retriever


@functools.lru_cache
def get_reranker() -> CrossEncoderReranker:
    """Build and cache the cross-encoder reranker."""
    settings = get_settings()
    reranker = CrossEncoderReranker(model_name=settings.reranker_model)
    logger.info("Built CrossEncoderReranker")
    return reranker


@functools.lru_cache
def get_generator() -> Generator:
    """Build and cache the generation pipeline."""
    settings = get_settings()
    generator = Generator(
        prompt_builder=PromptBuilder(),
        claude_client=ClaudeClient(
            api_key=settings.anthropic_api_key,
            model=settings.llm_model,
            max_tokens=settings.llm_max_tokens,
            temperature=settings.llm_temperature,
        ),
        citation_formatter=CitationFormatter(),
    )
    logger.info("Built Generator")
    return generator


@functools.lru_cache
def get_ingestion_pipeline() -> IngestionPipeline:
    """Build and cache the ingestion pipeline."""
    settings = get_settings()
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
    logger.info("Built IngestionPipeline")
    return pipeline
