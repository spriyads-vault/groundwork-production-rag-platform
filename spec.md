# Spec: Document Upload Panel, Source Browser & Eval Badges
Date: 2026-03-21
Status: ready for implementation

## What to build
The document management sidebar for Archival — a file upload panel with drag-and-drop
and progress tracking, a source browser showing all indexed documents from ChromaDB,
and live evaluation badges in the Topbar. This connects the existing frontend layout
shell to a new `GET /api/documents` backend endpoint, and replaces hardcoded eval
score placeholders with live data from the existing `GET /api/eval/latest` endpoint.

## Existing state
- Backend: FastAPI at `:8000`, routes in `src/api/routes.py`
  - `POST /api/ask` — accepts `{question}`, returns `{answer, citations, latency_ms}`
  - `POST /api/ingest` — accepts `UploadFile`, returns `{chunks_added, source}`
  - `GET /api/health` — returns `{status, version}`
  - `GET /api/eval/latest` — runs eval pipeline, returns `{faithfulness, answer_relevancy, passed}`
  - CORS configured for `localhost:3000`
  - ChromaDB collection named `"documents"` — metadata includes `source` (filename), `page`, `chunk_index`
  - Dependencies injected via `src/api/deps.py` — retriever uses `chromadb.PersistentClient`
- Frontend: Next.js 14 with Tailwind, layout shell (PageShell, Sidebar, Topbar)
  - Chat interface complete: ChatWindow, MessageBubble, CitationCard, ChatInput, TypingIndicator
  - `frontend/lib/types.ts` — exports Citation, Message, AskRequest, AskResponse, HealthResponse
  - `frontend/lib/api.ts` — axios client with `ask()` and `getHealth()`
  - `frontend/hooks/useAsk.ts` — chat state hook
  - Sidebar has placeholder "Upload Document" button and hardcoded nav
  - Topbar has hardcoded eval score badges (amber, static values)
  - No `components/upload/`, `components/sources/`, `hooks/useDocuments.ts`, `hooks/useUpload.ts` yet
  - TanStack Query NOT installed yet
  - axios IS installed

## Files to MODIFY

### 1. src/api/models.py — add DocumentInfo response model

Add after `IngestResponse`:

```python
class DocumentInfo(BaseModel):
    """Info about an indexed document."""

    filename: str
    chunk_count: int
    file_type: str
```

### 2. src/api/routes.py — add GET /api/documents endpoint

Add import for `DocumentInfo` from `src.api.models`.

Add a new dependency `get_chroma_collection` in `src/api/deps.py` that returns the
ChromaDB collection (or reuse the retriever's collection). However, to keep it simple
and avoid touching deps.py, use a function-local approach: inject `SettingsDep` and
create a ChromaDB client inline to query metadata.

**Actually simpler**: add a `get_chroma_collection` dependency in deps.py, then use it.

New route:

```python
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
```

Import `chromadb` at top of routes.py (already imported via deps — add direct import).
Import `DocumentInfo` from models.

### 3. frontend/lib/types.ts — add IndexedDocument, UploadState, EvalScores

Append to existing file:

```typescript
export interface IndexedDocument {
  filename: string;
  chunk_count: number;
  file_type: string;
}

export type UploadState = 'idle' | 'uploading' | 'success' | 'error';

export interface EvalScoresResponse {
  faithfulness: number;
  answer_relevancy: number;
  passed: boolean;
}
```

### 4. frontend/lib/api.ts — add getDocuments, uploadDocument, getEvalScores

Append to existing file:

```typescript
import type { IndexedDocument, EvalScoresResponse } from '@/lib/types';

export async function getDocuments(): Promise<IndexedDocument[]> {
  const response = await client.get<IndexedDocument[]>('/api/documents');
  return response.data;
}

export async function uploadDocument(
  file: File,
  onProgress?: (progress: number) => void,
): Promise<void> {
  const formData = new FormData();
  formData.append('file', file);
  await client.post('/api/ingest', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (event) => {
      if (event.total && onProgress) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    },
  });
}

export async function getEvalScores(): Promise<EvalScoresResponse> {
  const response = await client.get<EvalScoresResponse>('/api/eval/latest');
  return response.data;
}
```

### 5. frontend/hooks/useDocuments.ts — CREATE

Uses TanStack Query `useQuery` to fetch document list.

```typescript
'use client';

import { useQuery } from '@tanstack/react-query';
import { getDocuments } from '@/lib/api';
import type { IndexedDocument } from '@/lib/types';

interface UseDocumentsReturn {
  documents: IndexedDocument[];
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
}

export function useDocuments(): UseDocumentsReturn {
  const { data, isLoading, error, refetch } = useQuery<IndexedDocument[]>({
    queryKey: ['documents'],
    queryFn: getDocuments,
  });

  return {
    documents: data ?? [],
    isLoading,
    error: error as Error | null,
    refetch,
  };
}
```

**Returns:** `{ documents, isLoading, error, refetch }`

### 6. frontend/hooks/useUpload.ts — CREATE

Tracks upload state and progress, calls axios with `onUploadProgress`.

```typescript
'use client';

import { useState, useCallback } from 'react';
import { uploadDocument } from '@/lib/api';
import type { UploadState } from '@/lib/types';

interface UseUploadReturn {
  uploadState: UploadState;
  progress: number;
  error: string | null;
  uploadFile: (file: File) => Promise<void>;
  reset: () => void;
}

export function useUpload(onSuccess?: () => void): UseUploadReturn {
  const [uploadState, setUploadState] = useState<UploadState>('idle');
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);

  const uploadFile = useCallback(async (file: File): Promise<void> => {
    setUploadState('uploading');
    setProgress(0);
    setError(null);

    try {
      await uploadDocument(file, (p) => setProgress(p));
      setUploadState('success');
      onSuccess?.();
    } catch (err: unknown) {
      setUploadState('error');
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError('Upload failed. Please try again.');
      }
    }
  }, [onSuccess]);

  const reset = useCallback(() => {
    setUploadState('idle');
    setProgress(0);
    setError(null);
  }, []);

  return { uploadState, progress, error, uploadFile, reset };
}
```

`onSuccess` callback param allows the caller (Sidebar) to pass `refetch` from useDocuments.

### 7. frontend/components/upload/FileUploader.tsx — CREATE

Drag-and-drop zone + click to browse. Accepts `.pdf`, `.md`, `.txt` only.

**Props interface:**
```typescript
interface FileUploaderProps {
  onUpload: (file: File) => void;
  uploadState: UploadState;
  progress: number;
  error: string | null;
  onReset: () => void;
}
```

**Structure:**
- Outer: `<div>` with border-dashed styling
- Drop zone: handles `onDragOver`, `onDragLeave`, `onDrop` events
  - Drag highlight: border changes to accent colour when dragging over
- Hidden `<input type="file" accept=".pdf,.md,.txt">` triggered by clicking the zone
- **Idle state:**
  - Upload icon SVG (24×24, `text-text-muted`)
  - `"Drop files here"` in `text-sm text-text-muted`
  - `"or click to browse"` in `text-xs text-text-muted`
  - `"PDF, MD, TXT"` accepted format badge in `font-mono text-[10px]`
- **File selected (still idle):**
  - Show filename + file size (formatted)
  - Upload button: `<button>` styled with `bg-accent text-bg-primary` — triggers `onUpload(file)`
  - Cancel button to deselect
- **Uploading state:**
  - Progress bar: `<div>` with `bg-accent` width set to `{progress}%`, `transition-all` for smooth animation
  - Percentage text: `font-mono text-xs`
  - File name below bar
- **Success state:**
  - Checkmark icon + `"Upload complete"` in green-tinted text
  - Auto-resets to idle after 2 seconds (use `setTimeout` + `onReset`)
- **Error state:**
  - Error icon + error message in red-tinted text
  - "Try again" button that calls `onReset`

**File validation:**
- On drop/select, check file extension against `.pdf`, `.md`, `.txt`
- If invalid, show inline error — do not call `onUpload`

Max component length: ~130 lines.

### 8. frontend/components/sources/DocumentList.tsx — CREATE

Displays all indexed documents from useDocuments hook.

**Props interface:**
```typescript
interface DocumentListProps {
  documents: IndexedDocument[];
  isLoading: boolean;
}
```

**Structure:**
- Outer: `<div className="px-3 py-2">`
- Section label: `<div className="font-mono text-[10px] text-text-muted uppercase tracking-widest px-3 mb-2">Sources</div>`
- **Loading state:** 3 skeleton rows
  - Each: `<div className="flex items-center gap-3 px-3 py-2">` with:
    - `<div className="w-4 h-4 rounded bg-bg-elevated animate-pulse-slow" />`
    - `<div className="flex-1 h-3 rounded bg-bg-elevated animate-pulse-slow" />`
- **Empty state:**
  - `<div className="px-3 py-6 text-center">`
  - Folder icon SVG (24×24, `text-text-muted/30`)
  - `"No documents yet"` in `text-sm text-text-muted`
  - `"Upload your first document below"` in `text-xs text-text-muted`
- **Document list:** each document is a `<div>` (not clickable for now) with:
  - File type icon: different SVG per type
    - `pdf`: red-tinted document icon
    - `md`: blue-tinted hash icon
    - `txt`: default document icon
  - Filename: `<span className="text-sm text-text-primary truncate flex-1">`
  - Chunk count badge: `<span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-bg-elevated text-text-muted">{chunk_count} chunks</span>`
  - Row: `flex items-center gap-3 px-3 py-2 rounded-md hover:bg-bg-elevated transition-colors`

Max component length: ~100 lines.

### 9. frontend/components/layout/Sidebar.tsx — MODIFY

Replace the placeholder upload button and add DocumentList + FileUploader.

**Changes:**
- Import `useDocuments` from `@/hooks/useDocuments`
- Import `useUpload` from `@/hooks/useUpload`
- Import `DocumentList` from `@/components/sources/DocumentList`
- Import `FileUploader` from `@/components/upload/FileUploader`
- Call `useDocuments()` at top of component — get `{ documents, isLoading, refetch }`
- Call `useUpload(refetch)` — get `{ uploadState, progress, error, uploadFile, reset }`
- Replace the `{/* Navigation */}` `<nav>` section's inner content:
  - Keep the "Workspace" label and nav buttons
  - Add `<DocumentList documents={documents} isLoading={isLoading} />` after the nav buttons
- Replace the bottom section `{/* Bottom section */}`:
  - Replace the `"+ Upload Document"` placeholder button with:
    `<FileUploader onUpload={uploadFile} uploadState={uploadState} progress={progress} error={error} onReset={reset} />`
  - Keep the version text

### 10. frontend/components/layout/Topbar.tsx — MODIFY

Replace hardcoded eval score badges with live data from `/api/eval/latest`.

**Changes:**
- Add `'use client'` (already present)
- Import `{ useState, useEffect }` from React
- Import `{ getEvalScores }` from `@/lib/api`
- Import `type { EvalScoresResponse }` from `@/lib/types`
- Add state: `const [scores, setScores] = useState<EvalScoresResponse | null>(null)`
- Add `useEffect` to fetch on mount:
  ```typescript
  useEffect(() => {
    getEvalScores().then(setScores).catch(() => {/* silent — badges just don't show */});
  }, []);
  ```
- Badge colour logic:
  - **Green** (`bg-emerald-500/10 text-emerald-400`): metric >= threshold (faithfulness >= 0.85, relevancy >= 0.80)
  - **Amber** (`bg-amber-500/10 text-amber-400`): metric is within 0.05 below threshold (borderline)
  - **Red** (`bg-red-500/10 text-red-400`): metric is more than 0.05 below threshold
  - Helper function `getBadgeClasses(value: number, threshold: number): string`
- If `scores` is null (still loading or failed): show the model badge only, no eval badges
- If `scores` exists: show faithfulness and relevancy badges with computed colours
- Overall pass/fail indicator: small dot (green/red) next to the model badge

### 11. frontend/app/layout.tsx or providers — TanStack Query setup

Need a QueryClientProvider wrapping the app. Create a `frontend/components/Providers.tsx`:

```typescript
'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';

interface ProvidersProps {
  children: React.ReactNode;
}

export default function Providers({ children }: ProvidersProps) {
  const [queryClient] = useState(() => new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        retry: 1,
      },
    },
  }));

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
}
```

Then wrap `{children}` in `frontend/app/layout.tsx` with `<Providers>`.

## Files to NOT touch
- `CLAUDE.md`
- `.env` or any environment files
- `data/` directory
- Any git configuration
- `frontend/tailwind.config.ts` — no new tokens needed
- `frontend/app/globals.css` — no new styles needed
- Existing chat components (ChatWindow, MessageBubble, CitationCard, ChatInput, TypingIndicator)
- `frontend/hooks/useAsk.ts` — no changes needed
- `frontend/app/page.tsx` — no changes needed
- `frontend/components/layout/PageShell.tsx` — no changes needed

## Dependencies to install

```bash
cd frontend && npm install @tanstack/react-query
```

No other new dependencies. axios is already installed.

## Follow these existing patterns
- CLAUDE.md frontend rules: no `any`, explicit props interfaces, max 150 lines per component, one component per file
- CLAUDE.md frontend naming: PascalCase for components, camelCase for hooks/utils
- CLAUDE.md folder structure: `components/upload/` for upload components, `components/sources/` for source browser, `hooks/` for hooks
- Existing design tokens from `tailwind.config.ts`: `bg-primary`, `bg-surface`, `bg-elevated`, `text-primary`, `text-muted`, `accent`, `accent-hover`
- Existing font tokens: `font-display`, `font-body`, `font-mono`
- Existing shadows: `shadow-elevated`, `shadow-subtle`
- Existing animation: `animate-pulse-slow`
- Python: type hints, pathlib, logging, inject dependencies, pydantic models
- API client pattern: functions in `lib/api.ts` return typed `response.data`
- Hook pattern: hooks in `hooks/` own all state, components are pure UI

## Dependencies between files
1. `src/api/models.py` — add `DocumentInfo` (no new deps)
2. `src/api/routes.py` — add `/documents` route, imports `DocumentInfo`, uses `chromadb`
3. `frontend/lib/types.ts` — add `IndexedDocument`, `UploadState`, `EvalScoresResponse` (no new deps)
4. `frontend/lib/api.ts` — add `getDocuments`, `uploadDocument`, `getEvalScores` (imports new types)
5. `frontend/components/Providers.tsx` — TanStack Query provider (no project deps)
6. `frontend/app/layout.tsx` — wraps with Providers
7. `frontend/hooks/useDocuments.ts` — imports `getDocuments` from api.ts, uses TanStack Query
8. `frontend/hooks/useUpload.ts` — imports `uploadDocument` from api.ts, imports `UploadState` from types
9. `frontend/components/sources/DocumentList.tsx` — imports `IndexedDocument` from types
10. `frontend/components/upload/FileUploader.tsx` — imports `UploadState` from types
11. `frontend/components/layout/Sidebar.tsx` — imports DocumentList, FileUploader, useDocuments, useUpload
12. `frontend/components/layout/Topbar.tsx` — imports `getEvalScores`, `EvalScoresResponse` from api/types

## Implementation order
1. `cd frontend && npm install @tanstack/react-query`
2. Add `DocumentInfo` to `src/api/models.py`
3. Add `GET /documents` to `src/api/routes.py`
4. Add `IndexedDocument`, `UploadState`, `EvalScoresResponse` to `frontend/lib/types.ts`
5. Add `getDocuments`, `uploadDocument`, `getEvalScores` to `frontend/lib/api.ts`
6. Create `frontend/components/Providers.tsx` — QueryClientProvider
7. Modify `frontend/app/layout.tsx` — wrap with Providers
8. Create `frontend/hooks/useDocuments.ts`
9. Create `frontend/hooks/useUpload.ts`
10. Create `frontend/components/sources/DocumentList.tsx`
11. Create `frontend/components/upload/FileUploader.tsx`
12. Modify `frontend/components/layout/Sidebar.tsx` — wire DocumentList + FileUploader
13. Modify `frontend/components/layout/Topbar.tsx` — live eval badges
14. Run `cd frontend && npm run build` — no errors
15. Run `cd frontend && npx tsc --noEmit` — no type errors

## Acceptance criteria
- [ ] `GET /api/documents` returns `[{filename, chunk_count, file_type}]` from ChromaDB metadata
- [ ] `DocumentInfo` pydantic model in `src/api/models.py`
- [ ] `frontend/lib/types.ts` exports `IndexedDocument`, `UploadState`, `EvalScoresResponse`
- [ ] `frontend/lib/api.ts` exports `getDocuments()`, `uploadDocument()`, `getEvalScores()`
- [ ] `useDocuments` hook uses TanStack Query, returns `{ documents, isLoading, error, refetch }`
- [ ] `useUpload` hook tracks `uploadState`, `progress`, `error` — calls `onSuccess` callback
- [ ] `FileUploader` has drag-and-drop + click-to-browse, validates `.pdf .md .txt` only
- [ ] `FileUploader` shows progress bar during upload, success/error feedback after
- [ ] `DocumentList` shows skeleton loading, empty state, or doc list with file icons and chunk badges
- [ ] Sidebar wires DocumentList (nav area) and FileUploader (bottom section)
- [ ] Topbar fetches eval scores on mount, displays green/amber/red badges based on thresholds
- [ ] TanStack Query `QueryClientProvider` wraps the app in layout.tsx
- [ ] All components have explicit TypeScript interfaces for props (no `any` types)
- [ ] Every component is under 150 lines
- [ ] One component per file
- [ ] No hardcoded hex colours — all via Tailwind tokens
- [ ] `npm run build` completes with zero errors
- [ ] `npx tsc --noEmit` passes with zero type errors

## Out of scope
- Document deletion
- Document detail / preview page
- Search / filter within document list
- Pagination for large document lists
- Eval score history / charting
- WebSocket for real-time index updates
- Jest / React Testing Library tests (future spec)
- Mobile responsive layout

## Test command
```bash
cd frontend && npm run build && npx tsc --noEmit
```
