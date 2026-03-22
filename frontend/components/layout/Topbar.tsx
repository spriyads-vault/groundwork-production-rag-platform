'use client';

import { useState, useEffect } from 'react';
import { getHealth, getEvalScores } from '@/lib/api';
import type { EvalScoresResponse } from '@/lib/types';

interface TopbarProps {
  title: string;
}

function getScoreColor(value: number): string {
  if (value >= 0.85) return 'bg-[#4caf7d]/15 text-[#4caf7d] border border-[#4caf7d]/20';
  if (value >= 0.70) return 'bg-[#c9a96e]/15 text-[#c9a96e] border border-[#c9a96e]/20';
  return 'bg-[#e05c5c]/15 text-[#e05c5c] border border-[#e05c5c]/20';
}

export default function Topbar({ title }: TopbarProps) {
  const [connected, setConnected] = useState(false);
  const [scores, setScores] = useState<EvalScoresResponse | null>(null);

  useEffect(() => {
    getHealth()
      .then(() => setConnected(true))
      .catch(() => setConnected(false));

    getEvalScores()
      .then(setScores)
      .catch(() => {/* silent */});
  }, []);

  return (
    <header className="h-12 border-b border-[#ffffff06] bg-[#080909] px-6 flex items-center justify-between shrink-0">
      <h1 className="text-[#e8e6e1] text-sm font-medium">{title}</h1>

      <div className="flex items-center gap-2">
        {/* Connection status */}
        <div className="flex items-center gap-1.5">
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              connected ? 'bg-[#4caf7d] animate-pulse-slow' : 'bg-[#e05c5c]'
            }`}
          />
          <span className="font-mono text-[10px] text-[#6b6a66]">
            {connected ? 'connected' : 'offline'}
          </span>
        </div>

        {/* Model badge */}
        <span className="font-mono text-[10px] text-[#6b6a66] bg-[#111214] border border-[#ffffff10] px-2 py-0.5 rounded">
          claude sonnet
        </span>

        {/* Eval badges */}
        {scores && (
          <>
            <span className={`font-mono text-[10px] px-2 py-0.5 rounded ${getScoreColor(scores.faithfulness)}`}>
              faith {scores.faithfulness.toFixed(2)}
            </span>
            <span className={`font-mono text-[10px] px-2 py-0.5 rounded ${getScoreColor(scores.answer_relevancy)}`}>
              rel {scores.answer_relevancy.toFixed(2)}
            </span>
          </>
        )}
      </div>
    </header>
  );
}
