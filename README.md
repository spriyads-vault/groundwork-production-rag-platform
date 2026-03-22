# Groundwork

Production-grade RAG platform. Hybrid retrieval (BM25 +
vector search), cross-encoder reranking, source citations,
automated quality evaluation. FastAPI backend, Next.js frontend.

## Stack

| Backend | Frontend |
|---------|----------|
| Python 3.11, FastAPI | Next.js 14, TypeScript |
| ChromaDB, sentence-transformers | Tailwind CSS, TanStack Query |
| rank-bm25, cross-encoder | Zustand, Axios |
| Anthropic Claude, RAGAS | react-markdown |

## Prerequisites

- Python 3.11+
- Node.js 20+
- Anthropic API key — get one at console.anthropic.com

## Setup
```bash
# Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Environment
cp .env.example .env
# Add your key: ANTHROPIC_API_KEY=sk-ant-...

# Frontend
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
cd ..
```

## Run
```bash
# Terminal 1 — backend
source venv/bin/activate
uvicorn src.main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend && npm run dev
```

Open http://localhost:3000

## Ingest documents

Drop PDF, MD, or TXT files into data/raw/ then:
```bash
python scripts/ingest.py --source data/raw/
```

Or use the upload panel in the sidebar.

## Project structure
```
src/          FastAPI backend — retrieval, generation, API
frontend/     Next.js UI
scripts/      ingest.py, run_eval.py
data/raw/     source documents
data/eval/    evaluation dataset
tests/        mirrors src/ structure
```

## Evaluation
```bash
python scripts/run_eval.py
# Exits 0 if quality thresholds pass, 1 if they fail
```
