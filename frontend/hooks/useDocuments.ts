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
