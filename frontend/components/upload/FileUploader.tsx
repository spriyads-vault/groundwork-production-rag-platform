'use client';

import { useState, useRef, useCallback, useEffect } from 'react';
import type { UploadState } from '@/lib/types';

interface FileUploaderProps {
  onUpload: (file: File) => void;
  uploadState: UploadState;
  progress: number;
  error: string | null;
  onReset: () => void;
}

const ACCEPTED_EXTENSIONS = ['.pdf', '.md', '.txt'];

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function validateFile(file: File): string | null {
  const ext = '.' + file.name.split('.').pop()?.toLowerCase();
  if (!ACCEPTED_EXTENSIONS.includes(ext)) {
    return `Invalid file type. Accepted: ${ACCEPTED_EXTENSIONS.join(', ')}`;
  }
  return null;
}

export default function FileUploader({ onUpload, uploadState, progress, error, onReset }: FileUploaderProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (uploadState === 'success') {
      const timer = setTimeout(() => {
        onReset();
        setSelectedFile(null);
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [uploadState, onReset]);

  const handleFile = useCallback((file: File) => {
    setValidationError(null);
    const err = validateFile(file);
    if (err) {
      setValidationError(err);
      return;
    }
    setSelectedFile(file);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, [handleFile]);

  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
    if (inputRef.current) inputRef.current.value = '';
  }, [handleFile]);

  const handleCancel = useCallback(() => {
    setSelectedFile(null);
    setValidationError(null);
  }, []);

  if (uploadState === 'uploading') {
    return (
      <div className="border border-dashed border-border rounded-lg p-4">
        <div className="w-full h-1.5 rounded-full bg-bg-elevated overflow-hidden mb-2">
          <div className="h-full bg-accent transition-all rounded-full" style={{ width: `${progress}%` }} />
        </div>
        <div className="flex items-center justify-between">
          <span className="text-xs text-text-muted truncate">{selectedFile?.name}</span>
          <span className="font-mono text-xs text-text-muted">{progress}%</span>
        </div>
      </div>
    );
  }

  if (uploadState === 'success') {
    return (
      <div className="border border-dashed border-emerald-500/30 rounded-lg p-4 text-center">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="mx-auto text-emerald-400 mb-1">
          <polyline points="20 6 9 17 4 12" />
        </svg>
        <div className="text-sm text-emerald-400">Upload complete</div>
      </div>
    );
  }

  if (uploadState === 'error') {
    return (
      <div className="border border-dashed border-red-500/30 rounded-lg p-4 text-center">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className="mx-auto text-red-400 mb-1">
          <circle cx="12" cy="12" r="10" />
          <line x1="15" y1="9" x2="9" y2="15" />
          <line x1="9" y1="9" x2="15" y2="15" />
        </svg>
        <div className="text-sm text-red-400 mb-2">{error ?? 'Upload failed'}</div>
        <button onClick={onReset} className="text-xs text-text-muted hover:text-text-primary transition-colors">
          Try again
        </button>
      </div>
    );
  }

  if (selectedFile) {
    return (
      <div className="border border-dashed border-border rounded-lg p-4">
        <div className="text-sm text-text-primary truncate mb-1">{selectedFile.name}</div>
        <div className="text-xs text-text-muted mb-3">{formatFileSize(selectedFile.size)}</div>
        <div className="flex gap-2">
          <button
            onClick={() => onUpload(selectedFile)}
            className="flex-1 py-1.5 rounded-md text-xs font-medium bg-accent text-bg-primary hover:bg-accent-hover transition-colors"
          >
            Upload
          </button>
          <button
            onClick={handleCancel}
            className="flex-1 py-1.5 rounded-md text-xs font-medium text-text-muted hover:text-text-primary border border-border transition-colors"
          >
            Cancel
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
      onDragLeave={() => setIsDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') inputRef.current?.click(); }}
      className={`border border-dashed rounded-lg p-4 text-center cursor-pointer transition-colors ${
        isDragOver ? 'border-accent bg-accent/5' : 'border-border hover:border-accent'
      }`}
    >
      <input ref={inputRef} type="file" accept=".pdf,.md,.txt" onChange={handleInputChange} className="hidden" />
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5} className="mx-auto text-text-muted mb-1">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
        <polyline points="17 8 12 3 7 8" />
        <line x1="12" y1="3" x2="12" y2="15" />
      </svg>
      <div className="text-sm text-text-muted">Drop files here</div>
      <div className="text-xs text-text-muted">or click to browse</div>
      <div className="font-mono text-[10px] text-text-muted mt-1">PDF, MD, TXT</div>
      {validationError && (
        <div className="text-xs text-red-400 mt-2">{validationError}</div>
      )}
    </div>
  );
}
