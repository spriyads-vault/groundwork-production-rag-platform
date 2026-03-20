# Production RAG Application

## What this project does
A production-grade "Ask My Docs" RAG system with hybrid retrieval
(BM25 + vector search), cross-encoder reranking, proper source citations,
and an evaluation pipeline that fails CI if quality drops below threshold.
Includes a polished, premium React + TypeScript frontend.

## Tech stack

### Backend
- Language: Python 3.11
- Framework: FastAPI
- Vector DB: ChromaDB (local dev) / Qdrant (production)
- Embeddings: sentence-transformers / OpenAI text-embedding-3-small
- BM25: rank_bm25
- Reranking: cross-encoder/ms-marco-MiniLM-L-6-v2
- LLM: Anthropic Claude (claude-sonnet-4-6) via anthropic SDK
- Evaluation: RAGAS
- Testing: pytest
- Linting: ruff + mypy

### Frontend
- Framework: Next.js 14 (App Router)
- Language: TypeScript (strict mode)
- Styling: Tailwind CSS + CSS variables for design tokens
- State: Zustand for global state, TanStack Query for server state
- HTTP: axios with a shared API client
- Testing: Jest + React Testing Library
- Linting: ESLint + Prettier

## How to run

### Backend
- Start dev:   uvicorn src.main:app --reload --port 8000
- Run tests:   pytest tests/ -v --cov=src
- Lint:        ruff check . && mypy src/
- Evaluate:    python scripts/run_eval.py
- Ingest docs: python scripts/ingest.py --source data/raw/

### Frontend
- Start dev:   cd frontend && npm run dev
- Run tests:   npm test
- Lint:        npm run lint
- Build:       npm run build
- Type check:  npm run typecheck

## Folder structure

### Backend
src/
  ingestion/     → document loading, chunking, embedding, indexing
  retrieval/     → BM25, vector, hybrid fusion retriever
  reranking/     → cross-encoder reranker
  generation/    → prompt builder, Claude API, citation formatter
  evaluation/    → RAGAS metrics, eval runner, CI threshold check
  api/           → FastAPI routes, request/response models
  config.py      → all settings via pydantic-settings + env vars
  main.py        → app entry point
tests/           → mirrors src/ structure exactly
scripts/
  ingest.py      → document ingestion pipeline
  run_eval.py    → eval suite, exits 1 if below threshold
data/
  raw/           → source documents (PDF, MD, TXT)
  eval/          → eval_dataset.json (questions + ground truth)

### Frontend
frontend/
  app/           → Next.js App Router pages and layouts
  components/
    ui/          → reusable primitive components (Button, Input, Card)
    chat/        → ChatWindow, MessageBubble, CitationCard, TypingIndicator
    sources/     → SourcePanel, SourceBadge, DocumentList
    upload/      → FileUploader, UploadProgress
    layout/      → Sidebar, Topbar, PageShell
  hooks/         → useAsk, useDocuments, useUpload (all custom hooks)
  lib/
    api.ts       → axios API client, typed request/response functions
    types.ts     → shared TypeScript interfaces
    utils.ts     → formatters, helpers
  store/         → Zustand stores (chat.store.ts, docs.store.ts)
  styles/        → globals.css, design tokens

---

## Python rules (always follow)
- All functions must have type hints
- Max function length: 40 lines
- Max class length: 150 lines
- Use pathlib.Path — never string paths
- Inject dependencies — never instantiate inside classes
- Validate inputs at the boundary — fail fast
- Never bare except — always catch specific types
- No print() — use logging module
- No hardcoded secrets — use env vars via config.py only

## Python testing rules
- Test files mirror src: src/retrieval/hybrid.py → tests/retrieval/test_hybrid.py
- Unit tests must not touch live vector DB or real LLM API — use fakes/mocks
- Integration tests go in tests/integration/ tagged @pytest.mark.integration
- Run tests after every logical change
- Aim 90%+ coverage on retrieval, reranking, and generation logic

## Python naming conventions
- Files: snake_case
- Classes: PascalCase
- Functions/vars: snake_case
- Constants: UPPER_SNAKE_CASE

---

## Frontend rules (always follow)
- No `any` type in TypeScript — ever. Use `unknown` and narrow it
- Explicit interface for every component's props
- Max component length: 150 lines — split if longer
- One component per file — no multi-component files
- Colocate tests: ChatWindow.tsx → ChatWindow.test.tsx
- Never pass useState setters as props — use callbacks
- All API calls go through hooks in hooks/ — never fetch() inside a component
- Always handle loading, error, and empty states — never just the happy path
- Every interactive element must be button or anchor — never div with onClick
- All images must have alt text
- No hardcoded hex colours — use Tailwind tokens or CSS variables in globals.css
- API base URL from NEXT_PUBLIC_API_URL env var — never hardcoded
- Guard all window/localStorage: typeof window !== 'undefined'

## Frontend naming conventions
- Component files: PascalCase (ChatWindow.tsx)
- Hook files: camelCase prefixed with use (useAsk.ts)
- Utility files: camelCase (formatCitation.ts)
- Store files: camelCase suffixed with .store (chat.store.ts)
- Type files: colocated or in lib/types.ts

## Frontend key patterns
- useAsk hook owns all chat logic — ChatWindow is pure UI
- Citations render as collapsible cards below each answer
- Streaming responses: use ReadableStream from fetch, update message
  content incrementally — do not wait for full response
- File upload: multipart/form-data POST to /ingest, show progress bar
- Source panel: shows which documents are indexed, with doc metadata

---

## RAG-specific rules (always follow)

### Retrieval
- Hybrid retrieval is always BM25 + vector — never one retriever alone
- BM25 and vector scores must be normalised to [0,1] before fusion
- Use Reciprocal Rank Fusion (RRF) as default fusion strategy
- RRF formula: score = 1 / (k + rank) where k=60
- Retrieval always returns chunks WITH scores — never strip scores

### Reranking
- Cross-encoder reranker always runs after retrieval — never skip it
- Reranker input: list of (query, chunk_text) pairs
- Reranker output: chunks sorted by cross-encoder score, score attached
- Top-n after reranking is configurable via config — default 5

### Generation
- System prompt must always include:
    1. Role definition
    2. Instruction to cite every claim with [Source: file, page]
    3. Instruction to say "I don't have information about this"
       if no relevant context found — never answer from weights alone
- Every answer must have citations mapping claims to source chunks
- Citation format: [Source: filename.pdf, page 3]

### Chunking
- Default: 512 tokens, 50 token overlap
- Never chunk mid-sentence — use sentence boundary detection
- Every chunk must carry metadata: source filename, page number, chunk index

### Evaluation
- Eval dataset: data/eval/eval_dataset.json
- Metrics: faithfulness, answer_relevancy, context_precision, context_recall
- CI thresholds: faithfulness >= 0.85, answer_relevancy >= 0.80
- run_eval.py must exit code 1 if any metric is below threshold

---

## Hard rules — never break these
- Never modify .env files
- Never touch files outside stated task scope
- Always read a file before editing it
- Never assume file contents — read first
- No debug=True in any production code path
- Never commit API keys or secrets
- RAG answers must always cite sources or explicitly refuse — never hallucinate

---

## Skills available
- python-standards: apply when writing, editing, or reviewing
  any Python code or .py files. Loads QUICK_REFERENCE.md.
- frontend-standards: apply when writing, editing, or reviewing
  any frontend code — React components, TypeScript, hooks, CSS,
  Next.js pages, or any .tsx .ts .jsx .js file.
- code-review: apply when reviewing, auditing, checking a PR,
  or verifying any code meets standards before it ships.

---

## Gotchas (add to this list as you discover them)

### Backend
- ChromaDB requires documents and ids to be Python lists — never single strings
- RAGAS metrics require HuggingFace Dataset format — not plain Python dicts
- cross-encoder scores are raw logits, not probabilities — normalise before display
- sentence-transformers encode() returns numpy arrays — convert to list
  before storing in ChromaDB with .tolist()
- RRF k=60 is the standard — do not change without benchmarking

### Frontend
- Next.js App Router: server components cannot use useState, useEffect,
  or any browser API — mark client components with 'use client' at top
- TanStack Query v5: useQuery no longer accepts onSuccess/onError options —
  use the returned data/error directly
- Streaming from FastAPI: use Transfer-Encoding: chunked on the backend,
  ReadableStream on the frontend — do not use regular JSON response for streaming
- Tailwind purge: dynamic class names like text-${color}-500 get purged —
  use full class names or add to safelist in tailwind.config.ts