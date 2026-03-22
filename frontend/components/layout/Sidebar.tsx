'use client';

import { useDocuments } from '@/hooks/useDocuments';
import { useUpload } from '@/hooks/useUpload';
import DocumentList from '@/components/sources/DocumentList';
import FileUploader from '@/components/upload/FileUploader';

export default function Sidebar() {
  const { documents, isLoading, refetch } = useDocuments();
  const { uploadState, progress, error, uploadFile, reset } = useUpload(refetch);

  return (
    <aside className="w-[280px] shrink-0 h-screen bg-bg-surface border-r border-border flex flex-col">
      {/* Logo block */}
      <div className="px-5 py-5 border-b border-border">
        <div className="font-display text-xl text-text-primary">Archival</div>
        <span className="font-mono text-xs text-text-muted">Document Intelligence</span>
      </div>

      {/* Status indicator */}
      <div className="px-5 py-3 flex items-center gap-2">
        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse-slow" />
        <span className="font-mono text-xs text-text-muted">Connected</span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto px-3 py-2">
        <div className="font-mono text-[10px] text-text-muted uppercase tracking-widest px-3 mb-2">
          Workspace
        </div>

        <button className="flex items-center gap-3 w-full px-3 py-2 rounded-md text-sm text-text-primary bg-bg-elevated transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
            <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" />
          </svg>
          Library
        </button>

        <button className="flex items-center gap-3 w-full px-3 py-2 rounded-md text-sm text-text-muted hover:text-text-primary hover:bg-bg-elevated transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
          </svg>
          Ask
        </button>

        <button className="flex items-center gap-3 w-full px-3 py-2 rounded-md text-sm text-text-muted hover:text-text-primary hover:bg-bg-elevated transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" />
          </svg>
          Sources
        </button>

        <button className="flex items-center gap-3 w-full px-3 py-2 rounded-md text-sm text-text-muted hover:text-text-primary hover:bg-bg-elevated transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
            <path d="M18 20V10M12 20V4M6 20v-6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Evaluations
        </button>

        <DocumentList documents={documents} isLoading={isLoading} />
      </nav>

      {/* Bottom section */}
      <div className="px-4 py-4 border-t border-border">
        <FileUploader
          onUpload={uploadFile}
          uploadState={uploadState}
          progress={progress}
          error={error}
          onReset={reset}
        />
        <div className="font-mono text-[10px] text-text-muted mt-3 text-center">v1.0.0</div>
      </div>
    </aside>
  );
}
