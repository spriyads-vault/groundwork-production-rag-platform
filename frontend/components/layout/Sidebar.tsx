'use client';

import { useDocuments } from '@/hooks/useDocuments';
import { useUpload } from '@/hooks/useUpload';
import FileUploader from '@/components/upload/FileUploader';
import type { IndexedDocument } from '@/lib/types';

function getFileBadgeColor(type: string): string {
  if (type === 'pdf') return 'bg-red-500/20 text-red-400';
  if (type === 'md') return 'bg-blue-500/20 text-blue-400';
  return 'bg-[#3d3d3a]/30 text-[#6b6a66]';
}

function getFileLabel(type: string): string {
  return type.toUpperCase();
}

function DocumentItem({ doc }: { doc: IndexedDocument }) {
  return (
    <div className="flex items-center gap-2 py-1.5 px-2 rounded-md hover:bg-[#ffffff05] transition-colors">
      <span className={`shrink-0 w-6 h-6 flex items-center justify-center rounded font-mono text-[9px] font-medium ${getFileBadgeColor(doc.file_type)}`}>
        {getFileLabel(doc.file_type)}
      </span>
      <span className="text-[#6b6a66] text-xs truncate flex-1">{doc.filename}</span>
      <span className="text-[#3d3d3a] text-[10px] font-mono ml-auto">{doc.chunk_count}</span>
    </div>
  );
}

export default function Sidebar() {
  const { documents, isLoading, refetch } = useDocuments();
  const { uploadState, progress, error, uploadFile, reset } = useUpload(refetch);

  return (
    <aside className="w-[260px] shrink-0 h-screen bg-[#080909] flex flex-col">
      {/* Logo */}
      <div className="px-5 pt-5 pb-0">
        <div className="font-display text-lg text-[#e8e6e1]">Archival</div>
        <span className="font-mono text-[10px] text-[#3d3d3a] tracking-wider">Document Intelligence</span>
        <div className="border-t border-[#ffffff06] mt-4 mb-0" />
      </div>

      {/* Documents */}
      <div className="flex-1 overflow-y-auto px-3 py-3">
        <div className="font-mono text-[9px] text-[#3d3d3a] uppercase tracking-widest px-2 mb-2">
          DOCUMENTS
        </div>

        {isLoading && (
          <div className="space-y-1 px-2">
            {[0, 1, 2].map((i) => (
              <div key={i} className="flex items-center gap-2 py-1.5">
                <div className="w-6 h-6 rounded bg-[#ffffff05] animate-pulse-slow" />
                <div className="flex-1 h-3 rounded bg-[#ffffff05] animate-pulse-slow" />
              </div>
            ))}
          </div>
        )}

        {!isLoading && documents.length === 0 && (
          <div className="px-2 py-4 text-center">
            <div className="text-xs text-[#3d3d3a]">No documents yet</div>
          </div>
        )}

        {!isLoading && documents.length > 0 && (
          <div className="space-y-0.5">
            {documents.map((doc) => (
              <DocumentItem key={doc.filename} doc={doc} />
            ))}
          </div>
        )}
      </div>

      {/* Upload zone */}
      <div className="px-3 pb-4">
        <FileUploader
          onUpload={uploadFile}
          uploadState={uploadState}
          progress={progress}
          error={error}
          onReset={reset}
        />
      </div>
    </aside>
  );
}
