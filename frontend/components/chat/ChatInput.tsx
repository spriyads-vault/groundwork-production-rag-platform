'use client';

import { useState, useRef, type KeyboardEvent, type FormEvent } from 'react';

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
}

export default function ChatInput({ onSend, isLoading }: ChatInputProps) {
  const [input, setInput] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const canSend = input.trim().length > 0 && !isLoading;

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!canSend) return;
    onSend(input.trim());
    setInput('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (canSend) {
        onSend(input.trim());
        setInput('');
        if (textareaRef.current) {
          textareaRef.current.style.height = 'auto';
        }
      }
    }
  }

  function handleChange(value: string) {
    if (value.length > 1000) return;
    setInput(value);

    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      const maxHeight = 5 * 24;
      textarea.style.height = `${Math.min(textarea.scrollHeight, maxHeight)}px`;
    }
  }

  return (
    <div className="bg-[#0b0c0e] border-t border-[#ffffff08] px-6 py-4">
      <form onSubmit={handleSubmit} className="relative">
        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => handleChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question about your documents..."
          rows={1}
          maxLength={1000}
          disabled={isLoading}
          className="w-full bg-[#111214] border border-[#ffffff12] rounded-[10px] px-4 py-3 pr-12 text-[#e8e6e1] text-sm placeholder:text-[#3d3d3a] resize-none focus:border-[#c9a96e40] focus:outline-none"
          style={{ minHeight: '44px' }}
        />

        <button
          type="submit"
          disabled={!canSend}
          className={`absolute right-2 bottom-2 rounded-md p-1.5 transition-all duration-150 ${
            canSend
              ? 'bg-[#c9a96e] text-[#0b0c0e]'
              : 'bg-transparent text-[#3d3d3a]'
          } disabled:cursor-not-allowed`}
        >
          {isLoading ? (
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" className="animate-spin">
              <circle cx="8" cy="8" r="6" stroke="currentColor" strokeWidth="2" strokeDasharray="28" strokeDashoffset="8" strokeLinecap="round" />
            </svg>
          ) : (
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M8 12V4M8 4L4 8M8 4L12 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          )}
        </button>
      </form>

      <div className="flex items-center justify-between mt-1.5 px-1">
        <span className="text-[#3d3d3a] text-[10px] font-mono">
          ↵ send  ⇧↵ new line
        </span>
        <span className="text-[#3d3d3a] text-[10px] font-mono">
          {input.length} / 1000
        </span>
      </div>
    </div>
  );
}
