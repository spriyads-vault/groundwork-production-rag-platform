'use client';

import type { IndexedDocument } from '@/lib/types';

interface DocumentListProps {
  documents: IndexedDocument[];
  isLoading: boolean;
}

function FileIcon({ type }: { type: string }) {
  if (type === 'pdf') {
    return (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-red-400 shrink-0">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
        <polyline points="14 2 14 8 20 8" />
      </svg>
    );
  }
  if (type === 'md') {
    return (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-blue-400 shrink-0">
        <line x1="4" y1="9" x2="20" y2="9" />
        <line x1="4" y1="15" x2="20" y2="15" />
        <line x1="10" y1="3" x2="8" y2="21" />
        <line x1="16" y1="3" x2="14" y2="21" />
      </svg>
    );
  }
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="text-text-muted shrink-0">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
    </svg>
  );
}

export default function DocumentList({ documents, isLoading }: DocumentListProps) {
  return (
    <div className="px-3 py-2">
      <div className="font-mono text-[10px] text-text-muted uppercase tracking-widest px-3 mb-2">
        Sources
      </div>

      {isLoading && (
        <div className="space-y-1">
          {[0, 1, 2].map((i) => (
            <div key={i} className="flex items-center gap-3 px-3 py-2">
              <div className="w-4 h-4 rounded bg-bg-elevated animate-pulse-slow" />
              <div className="flex-1 h-3 rounded bg-bg-elevated animate-pulse-slow" />
            </div>
          ))}
        </div>
      )}

      {!isLoading && documents.length === 0 && (
        <div className="px-3 py-6 text-center">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="mx-auto text-text-muted/30 mb-2">
            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
          </svg>
          <div className="text-sm text-text-muted">No documents yet</div>
          <div className="text-xs text-text-muted">Upload your first document below</div>
        </div>
      )}

      {!isLoading && documents.length > 0 && (
        <div className="space-y-0.5">
          {documents.map((doc) => (
            <div
              key={doc.filename}
              className="flex items-center gap-3 px-3 py-2 rounded-md hover:bg-bg-elevated transition-colors"
            >
              <FileIcon type={doc.file_type} />
              <span className="text-sm text-text-primary truncate flex-1">
                {doc.filename}
              </span>
              <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-bg-elevated text-text-muted">
                {doc.chunk_count} chunks
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
