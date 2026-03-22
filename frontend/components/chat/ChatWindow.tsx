'use client';

import { useRef, useEffect } from 'react';
import MessageBubble from '@/components/chat/MessageBubble';
import TypingIndicator from '@/components/chat/TypingIndicator';
import type { Message } from '@/lib/types';

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  onSend?: (question: string) => void;
}

const EXAMPLE_QUESTIONS = [
  'What is the treatment for hypertension?',
  'What are NHS waiting time targets?',
  'What medications are first-line for type 2 diabetes?',
];

export default function ChatWindow({ messages, isLoading, onSend }: ChatWindowProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = scrollRef.current;
    if (container) {
      container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
    }
  }, [messages.length, isLoading]);

  const hasMessages = messages.length > 0;

  if (!hasMessages) {
    return (
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-6">
        <div className="flex flex-col items-center justify-center h-full gap-4">
          <h2 className="font-display text-5xl text-[#1e2024]" style={{ fontSize: '48px' }}>
            Archival
          </h2>
          <p className="text-[#3d3d3a] text-sm font-mono">
            Ask anything about your documents
          </p>
          <div className="flex flex-wrap justify-center gap-2 mt-2">
            {EXAMPLE_QUESTIONS.map((question) => (
              <button
                key={question}
                type="button"
                onClick={() => onSend?.(question)}
                className="border border-[#ffffff08] hover:border-[#c9a96e30] text-[#6b6a66] text-xs rounded-full px-3 py-1.5 transition-colors"
              >
                {question}
              </button>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div ref={scrollRef} className="flex-1 overflow-y-auto p-6">
      <div className="flex flex-col gap-4">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        {isLoading && <TypingIndicator />}
      </div>
    </div>
  );
}
