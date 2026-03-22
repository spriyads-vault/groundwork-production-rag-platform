'use client';

import { useState } from 'react';
import type { Citation } from '@/lib/types';

interface CitationCardProps {
  citations: Citation[];
}

function getFileExtension(filename: string): string {
  const ext = filename.split('.').pop()?.toLowerCase() ?? '';
  if (ext === 'pdf') return 'PDF';
  if (ext === 'md') return 'MD';
  return 'TXT';
}

function getFileBadgeColor(ext: string): string {
  if (ext === 'PDF') return 'bg-red-500/20 text-red-400';
  if (ext === 'MD') return 'bg-blue-500/20 text-blue-400';
  return 'bg-[#3d3d3a]/30 text-[#6b6a66]';
}

export default function CitationCard({ citations }: CitationCardProps) {
  const [expanded, setExpanded] = useState(false);

  if (citations.length === 0) return null;

  return (
    <div className="bg-[#0d0e10] border border-[#ffffff08] rounded-lg mt-2">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="flex items-center justify-between w-full px-3 py-2 hover:bg-[#ffffff05] transition-colors rounded-lg"
      >
        <span className="text-[#6b6a66] text-xs font-mono">Sources</span>
        <svg
          width="12"
          height="12"
          viewBox="0 0 12 12"
          fill="none"
          className={`text-[#6b6a66] transition-transform duration-200 ${expanded ? 'rotate-180' : ''}`}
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

      <div
        className="overflow-hidden transition-all duration-200 ease-in-out"
        style={{ maxHeight: expanded ? '500px' : '0px' }}
      >
        {citations.map((citation) => {
          const ext = getFileExtension(citation.source);
          return (
            <div
              key={`${citation.source}-${citation.page}`}
              className="flex items-center gap-3 px-3 py-2 border-t border-[#ffffff06]"
            >
              <span className={`shrink-0 w-6 h-6 flex items-center justify-center rounded font-mono text-[9px] font-medium ${getFileBadgeColor(ext)}`}>
                {ext}
              </span>
              <span className="text-[#9a9891] text-xs truncate flex-1">
                {citation.source}
              </span>
              <span className="bg-[#3d3d3a]/30 text-[#3d3d3a] font-mono text-[10px] rounded-sm px-1.5">
                p.{citation.page}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
