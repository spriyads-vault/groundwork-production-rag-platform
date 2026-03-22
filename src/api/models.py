"""Pydantic request/response models for the API layer."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Request body for the /ask endpoint."""

    question: str = Field(min_length=1, max_length=1000)


class Citation(BaseModel):
    """A source citation referencing a document and page."""

    source: str
    page: int


class AskResponse(BaseModel):
    """Response from the /ask endpoint with answer, citations, and latency."""

    answer: str
    citations: list[Citation]
    latency_ms: int


class IngestResponse(BaseModel):
    """Response from the /ingest endpoint."""

    chunks_added: int
    source: str


class HealthResponse(BaseModel):
    """Response from the /health endpoint."""

    status: str
    version: str


class DocumentInfo(BaseModel):
    """Info about an indexed document."""

    filename: str
    chunk_count: int
    file_type: str


class EvalScoresResponse(BaseModel):
    """Response from the /eval/latest endpoint."""

    faithfulness: float
    answer_relevancy: float
    passed: bool
    message: str = ""
