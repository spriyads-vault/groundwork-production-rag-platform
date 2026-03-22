'use client';

import { useState, useEffect } from 'react';
import { getEvalScores } from '@/lib/api';
import type { EvalScoresResponse } from '@/lib/types';

interface TopbarProps {
  title: string;
}

function getBadgeClasses(value: number, threshold: number): string {
  if (value >= threshold) {
    return 'bg-emerald-500/10 text-emerald-400';
  }
  if (value >= threshold - 0.05) {
    return 'bg-amber-500/10 text-amber-400';
  }
  return 'bg-red-500/10 text-red-400';
}

export default function Topbar({ title }: TopbarProps) {
  const [scores, setScores] = useState<EvalScoresResponse | null>(null);

  useEffect(() => {
    getEvalScores()
      .then(setScores)
      .catch(() => {/* silent — badges just don't show */});
  }, []);

  return (
    <header className="h-14 border-b border-border bg-bg-surface px-6 flex items-center justify-between shrink-0">
      <h1 className="font-body text-lg font-medium text-text-primary">{title}</h1>
      <div className="flex items-center gap-3">
        {scores && (
          <div className={`w-2 h-2 rounded-full ${scores.passed ? 'bg-emerald-500' : 'bg-red-500'}`} />
        )}
        <span className="font-mono text-xs px-2.5 py-1 rounded-md bg-bg-elevated text-text-muted">
          claude-sonnet-4-6
        </span>
        {scores && (
          <>
            <span className={`font-mono text-xs px-2.5 py-1 rounded-md ${getBadgeClasses(scores.faithfulness, 0.85)}`}>
              Faithfulness {scores.faithfulness.toFixed(2)}
            </span>
            <span className={`font-mono text-xs px-2.5 py-1 rounded-md ${getBadgeClasses(scores.answer_relevancy, 0.80)}`}>
              Relevancy {scores.answer_relevancy.toFixed(2)}
            </span>
          </>
        )}
      </div>
    </header>
  );
}
