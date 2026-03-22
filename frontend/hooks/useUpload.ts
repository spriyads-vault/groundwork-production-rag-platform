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
