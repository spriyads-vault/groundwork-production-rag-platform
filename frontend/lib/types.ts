export interface Citation {
  source: string;
  page: number;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  citations: Citation[];
  timestamp: Date;
  isStreaming?: boolean;
}

export interface AskRequest {
  question: string;
}

export interface AskResponse {
  answer: string;
  citations: Citation[];
  latency_ms: number;
}

export interface HealthResponse {
  status: string;
  version: string;
}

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
