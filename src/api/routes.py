"""FastAPI routes for the RAG platform API."""

import logging
import tempfile
import time
from pathlib import Path
from typing import Annotated

import chromadb
from fastapi import APIRouter, Depends, UploadFile

from src.api.deps import (
    get_generator,
    get_ingestion_pipeline,
    get_reranker,
    get_retriever,
    get_settings,
)
from src.api.models import (
    AskRequest,
    AskResponse,
    Citation,
    DocumentInfo,
    EvalScoresResponse,
    HealthResponse,
    IngestResponse,
)
from src.config import Settings
from src.generation.generator import Generator
from src.ingestion.pipeline import IngestionPipeline
from src.reranking.cross_encoder import CrossEncoderReranker
from src.retrieval.hybrid import HybridRetriever

logger = logging.getLogger(__name__)

router = APIRouter()

RetrieverDep = Annotated[HybridRetriever, Depends(get_retriever)]
RerankerDep = Annotated[CrossEncoderReranker, Depends(get_reranker)]
GeneratorDep = Annotated[Generator, Depends(get_generator)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
PipelineDep = Annotated[IngestionPipeline, Depends(get_ingestion_pipeline)]


@router.post("/ask", response_model=AskResponse)
def ask(
    request: AskRequest,
    retriever: RetrieverDep,
    reranker: RerankerDep,
    generator: GeneratorDep,
    settings: SettingsDep,
) -> AskResponse:
    """Retrieve, rerank, and generate an answer with citations."""
    start = time.perf_counter()

    chunks = retriever.retrieve(request.question)
    reranked = reranker.rerank(
        request.question, chunks, settings.reranker_top_n
    )
    result = generator.generate(request.question, reranked)

    end = time.perf_counter()
    latency_ms = int((end - start) * 1000)

    citations = [
        Citation(source=c.source, page=c.page)
        for c in result.citations
    ]

    logger.info(
        "Answered question in %dms with %d citations",
        latency_ms,
        len(citations),
    )
    return AskResponse(
        answer=result.answer,
        citations=citations,
        latency_ms=latency_ms,
    )


@router.post("/ingest", response_model=IngestResponse)
def ingest(
    file: UploadFile,
    pipeline: PipelineDep,
) -> IngestResponse:
    """Upload a file and ingest it into the document store."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir) / (file.filename or "upload")
        tmp_path.write_bytes(file.file.read())
        result = pipeline.run(Path(tmp_dir))

    source = file.filename or "unknown"
    logger.info("Ingested %d chunks from %s", result.chunks_indexed, source)
    return IngestResponse(
        chunks_added=result.chunks_indexed,
        source=source,
    )


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return service health status."""
    return HealthResponse(status="ok", version="1.0.0")


@router.get("/documents", response_model=list[DocumentInfo])
def list_documents(settings: SettingsDep) -> list[DocumentInfo]:
    """List all indexed documents with chunk counts."""
    client = chromadb.PersistentClient(path=str(settings.chroma_persist_directory))
    collection = client.get_or_create_collection(name=settings.chroma_collection_name)

    result = collection.get(include=["metadatas"])
    metadatas = result.get("metadatas") or []

    doc_chunks: dict[str, int] = {}
    for meta in metadatas:
        if meta:
            source = str(meta.get("source", "unknown"))
            doc_chunks[source] = doc_chunks.get(source, 0) + 1

    documents = []
    for filename, chunk_count in sorted(doc_chunks.items()):
        suffix = Path(filename).suffix.lstrip(".").lower() or "txt"
        documents.append(DocumentInfo(
            filename=filename,
            chunk_count=chunk_count,
            file_type=suffix,
        ))
    return documents


@router.get("/eval/latest", response_model=EvalScoresResponse)
def eval_latest() -> EvalScoresResponse:
    """Return placeholder eval scores until evaluation pipeline is configured."""
    return EvalScoresResponse(
        faithfulness=0.0,
        answer_relevancy=0.0,
        passed=False,
        message="Evaluation not yet configured",
    )