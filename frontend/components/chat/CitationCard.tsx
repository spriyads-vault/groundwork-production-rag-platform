'use client';

import { useState } from 'react';
import type { Citation } from '@/lib/types';

interface CitationCardProps {
  citations: Citation[];
}

export default function CitationCard({ citations }: CitationCardProps) {
  const [expanded, setExpanded] = useState(false);

  if (citations.length === 0) return null;

  return (
    <div className="mt-2">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="flex items-center gap-1.5 font-mono text-xs text-text-muted hover:text-text-primary transition-colors"
      >
        <span>
          {citations.length} source{citations.length !== 1 ? 's' : ''}
        </span>
        <svg
          width="12"
          height="12"
          viewBox="0 0 12 12"
          fill="none"
          className={`transition-transform ${expanded ? 'rotate-180' : ''}`}
        >
          <path
            d="M3 4.5L6 7.5L9 4.5"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>

      {expanded && (
        <div className="mt-2 overflow-hidden">
          {citations.map((citation, index) => (
            <div
              key={`${citation.source}-${citation.page}`}
              className={`flex items-center gap-2.5 py-2 ${
                index < citations.length - 1 ? 'border-b border-border' : ''
              }`}
            >
              <svg
                width="16"
                height="16"
                viewBox="0 0 16 16"
                fill="none"
                className="text-text-muted shrink-0"
              >
                <path
                  d="M9.333 1.333H4a1.333 1.333 0 0 0-1.333 1.334v10.666A1.333 1.333 0 0 0 4 14.667h8a1.333 1.333 0 0 0 1.333-1.334V5.333l-4-4Z"
                  stroke="currentColor"
                  strokeWidth="1.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
                <path
                  d="M9.333 1.333v4h4"
                  stroke="currentColor"
                  strokeWidth="1.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <span className="text-sm text-text-primary">{citation.source}</span>
              <span className="font-mono text-xs px-2 py-0.5 rounded bg-bg-elevated text-text-muted">
                p. {citation.page}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
