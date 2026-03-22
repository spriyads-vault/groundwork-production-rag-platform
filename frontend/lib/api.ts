import axios from 'axios';
import type { AskResponse, EvalScoresResponse, HealthResponse, IndexedDocument } from '@/lib/types';

const client = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30_000,
});

export async function ask(question: string): Promise<AskResponse> {
  const response = await client.post<AskResponse>('/api/ask', { question });
  return response.data;
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await client.get<HealthResponse>('/api/health');
  return response.data;
}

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
