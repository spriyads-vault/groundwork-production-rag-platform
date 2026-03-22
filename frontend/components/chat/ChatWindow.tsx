'use client';

import { useRef, useEffect } from 'react';
import MessageBubble from '@/components/chat/MessageBubble';
import TypingIndicator from '@/components/chat/TypingIndicator';
import type { Message } from '@/lib/types';

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
}

export default function ChatWindow({ messages, isLoading }: ChatWindowProps) {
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
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-6 py-4">
        <div className="flex flex-col items-center justify-center h-full gap-4">
          <svg
            width="48"
            height="48"
            viewBox="0 0 48 48"
            fill="none"
            className="text-text-muted/30"
          >
            <path
              d="M42 23c.02 2.62-.56 5.21-1.7 7.56a16.07 16.07 0 0 1-14.3 8.94c-2.62.02-5.21-.56-7.56-1.7L6 42l4.2-12.44A16.07 16.07 0 0 1 9.26 22a16.07 16.07 0 0 1 8.94-14.3A15.45 15.45 0 0 1 25.76 6h.94a16.02 16.02 0 0 1 15.3 15.3V23Z"
              stroke="currentColor"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <h2 className="font-display text-2xl text-text-primary">Ask Archival</h2>
          <p className="text-text-muted text-sm">
            Ask questions about your documents and get cited answers
          </p>
          <div className="flex flex-wrap justify-center gap-2 mt-2">
            <button
              type="button"
              className="border border-border rounded-full px-4 py-2 text-sm text-text-muted hover:border-accent hover:text-accent transition-colors"
            >
              What are the key findings?
            </button>
            <button
              type="button"
              className="border border-border rounded-full px-4 py-2 text-sm text-text-muted hover:border-accent hover:text-accent transition-colors"
            >
              Summarize the main topics
            </button>
            <button
              type="button"
              className="border border-border rounded-full px-4 py-2 text-sm text-text-muted hover:border-accent hover:text-accent transition-colors"
            >
              What data supports this conclusion?
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div ref={scrollRef} className="flex-1 overflow-y-auto px-6 py-4">
      <div className="flex flex-col gap-4">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        {isLoading && <TypingIndicator />}
      </div>
    </div>
  );
}
