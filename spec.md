# Spec: Ingestion Pipeline
Date: 2026-03-20
Status: ready for implementation

## What to build
A document ingestion pipeline that loads PDF, Markdown, and plain-text files
from a source directory, splits them into token-counted chunks with sentence
boundary detection, embeds each chunk using sentence-transformers
(all-MiniLM-L6-v2), and stores everything in ChromaDB with full provenance
metadata (source filename, page number, chunk index). The pipeline is exposed
as a CLI tool (`scripts/ingest.py --source data/raw/`) so developers and CI
can re-index documents in a single command. Every component uses dependency
injection so it can be tested and swapped independently.

## Files to CREATE (new files)

### Source modules
- `src/__init__.py` — empty package init
- `src/config.py` — pydantic-settings `Settings` class: chunk size (512),
  overlap (50), embedding model name, ChromaDB collection name, ChromaDB
  persist directory, all from env vars with sensible defaults
- `src/ingestion/__init__.py` — empty package init
- `src/ingestion/models.py` — dataclasses: `Document` (content, metadata
  with source filename and page number), `Chunk` (text, metadata with source
  filename, page number, chunk index)
- `src/ingestion/loader.py` — `DocumentLoader` protocol and
  `FileDocumentLoader` implementation: walks a directory and loads `.pdf`
  (via `PyPDF2`), `.md`, and `.txt` files into `Document` objects with
  per-page extraction for PDFs and page=1 for single-page formats
- `src/ingestion/chunker.py` — `Chunker` protocol and
  `SentenceBoundaryChunker` implementation: splits text at sentence
  boundaries using `nltk.tokenize.sent_tokenize`, accumulates sentences up
  to 512 tokens (counted via `tiktoken` cl100k_base tokeniser), slides with
  50-token overlap by replaying trailing sentences, never splits mid-sentence
- `src/ingestion/embedder.py` — `Embedder` protocol and
  `SentenceTransformerEmbedder` implementation: wraps
  `sentence_transformers.SentenceTransformer`, encodes a batch of texts,
  converts numpy arrays to Python lists via `.tolist()`
- `src/ingestion/indexer.py` — `Indexer` protocol and `ChromaIndexer`
  implementation: takes a `chromadb.ClientAPI`, upserts chunks + embeddings
  into a named collection with metadata dicts; ids and documents are always
  Python lists (ChromaDB gotcha)
- `src/ingestion/pipeline.py` — `IngestionPipeline` class: accepts a
  `DocumentLoader`, `Chunker`, `Embedder`, and `Indexer` via constructor
  injection; orchestrates load → chunk → embed → index with logging at each
  stage; returns an `IngestionResult` dataclass with counts

### CLI
- `scripts/ingest.py` — `argparse` CLI: `--source` (required, path to
  source directory); builds real dependencies from `Settings`, constructs
  `IngestionPipeline`, runs it, logs summary; uses `if __name__ == "__main__"`
  guard

### Tests
- `tests/__init__.py` — empty package init
- `tests/ingestion/__init__.py` — empty package init
- `tests/ingestion/test_models.py` — tests for `Document` and `Chunk`
  dataclasses
- `tests/ingestion/test_loader.py` — tests for `FileDocumentLoader`:
  loads `.txt`, `.md`, `.pdf` fixtures from a tmp_path; verifies metadata
  (filename, page numbers); verifies unsupported extensions are skipped
- `tests/ingestion/test_chunker.py` — tests for `SentenceBoundaryChunker`:
  verifies chunk token count <= 512; verifies overlap exists between
  consecutive chunks; verifies no mid-sentence splits; verifies short
  documents produce a single chunk; verifies empty input returns empty list
- `tests/ingestion/test_embedder.py` — tests for
  `SentenceTransformerEmbedder`: verifies output is `list[list[float]]`
  (not numpy); verifies output dimension matches model; uses a real model
  (lightweight, no mock needed for all-MiniLM-L6-v2)
- `tests/ingestion/test_indexer.py` — tests for `ChromaIndexer`: uses an
  in-memory `chromadb.Client()` (no mock needed); verifies chunks are
  retrievable after indexing; verifies metadata is stored correctly;
  verifies ids and documents are Python lists
- `tests/ingestion/test_pipeline.py` — tests for `IngestionPipeline`:
  injects fake/stub implementations of all four protocols; verifies
  end-to-end orchestration; verifies logging calls; verifies result counts

### Data directory
- `data/raw/` — empty directory (create with `.gitkeep`)

### Project config
- `pyproject.toml` — project metadata, dependencies (fastapi, uvicorn,
  pydantic-settings, chromadb, sentence-transformers, PyPDF2, nltk,
  tiktoken, rank-bm25, anthropic, ragas), dev dependencies (pytest,
  pytest-cov, ruff, mypy), ruff and mypy config sections, pytest config
- `requirements.txt` — pinned versions of all dependencies for reproducible
  installs

## Files to MODIFY (existing files)
- `scripts/` — directory already exists but contains only `sec.sh`;
  adding `ingest.py` alongside it (no modification to `sec.sh`)

## Files to NOT touch
- `CLAUDE.md` — project rules, never modify
- `QUICK_REFERENCE.md` — design principles reference
- `.claude/` — all settings, skills, commands
- `scripts/sec.sh` — security hook
- `docs/` — documentation directory
- `.env` — never touch env files (hard rule)

## Follow these existing patterns
- Look at `CLAUDE.md` "Folder structure → Backend" for the canonical
  `src/ingestion/` layout
- Use `CLAUDE.md` "Python rules" section: type hints on every function,
  max 40 lines per function, max 150 lines per class, `pathlib.Path`
  everywhere, dependency injection, `logging` module (never `print`),
  specific exception types (never bare `except`)
- Use `CLAUDE.md` "Chunking" rules: 512 tokens, 50 token overlap,
  sentence boundary detection, every chunk carries metadata
- Use `CLAUDE.md` "Gotchas → Backend": ChromaDB requires Python lists
  for documents and ids; sentence-transformers returns numpy arrays —
  convert with `.tolist()`
- Use `QUICK_REFERENCE.md` design principles: SRP (one responsibility
  per class), encapsulation (protocols for abstractions), loose coupling
  (inject dependencies, never instantiate inside classes)

## Acceptance criteria
- [ ] `python scripts/ingest.py --source data/raw/` runs end-to-end when given a directory containing `.pdf`, `.md`, and `.txt` files
- [ ] PDF files are loaded with per-page extraction; each page becomes a separate `Document` with correct page number metadata
- [ ] Markdown and text files are loaded as single `Document` objects with page number 1
- [ ] Chunks are <= 512 tokens (measured by tiktoken cl100k_base)
- [ ] Consecutive chunks overlap by approximately 50 tokens
- [ ] No chunk splits mid-sentence — every chunk starts and ends at a sentence boundary
- [ ] Chunks carry metadata: `source` (filename), `page` (page number), `chunk_index` (sequential integer)
- [ ] Embeddings are stored as `list[float]` (not numpy arrays) in ChromaDB
- [ ] ChromaDB collection is queryable after ingestion (documents, embeddings, and metadata all present)
- [ ] All settings (chunk size, overlap, model name, collection name, persist dir) come from `Settings` via env vars with defaults
- [ ] Every class receives its dependencies via constructor — no internal instantiation
- [ ] All functions have type hints
- [ ] No function exceeds 40 lines; no class exceeds 150 lines
- [ ] `pathlib.Path` used everywhere — no string paths
- [ ] `logging` module used — no `print()` calls
- [ ] All existing tests still pass
- [ ] Linting passes with no new errors (`ruff check . && mypy src/`)
- [ ] No new type errors

## Out of scope
- FastAPI routes / REST API layer — that is `src/api/`
- Retrieval (BM25, vector search, hybrid fusion) — that is `src/retrieval/`
- Reranking — that is `src/reranking/`
- Generation / LLM calls — that is `src/generation/`
- Evaluation / RAGAS — that is `src/evaluation/`
- Frontend — entirely separate
- Production Qdrant support — ChromaDB only for now
- OpenAI embeddings — sentence-transformers only for now
- Streaming or async ingestion — synchronous is fine
- Document deduplication or incremental updates
- Authentication or access control

## Test command
```bash
pytest tests/ingestion/ -v --cov=src/ingestion
```
