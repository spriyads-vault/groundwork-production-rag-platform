'use client';

import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import CitationCard from '@/components/chat/CitationCard';
import type { Message } from '@/lib/types';

interface MessageBubbleProps {
  message: Message;
}

function formatTime(date: Date): string {
  const hours = date.getHours();
  const minutes = date.getMinutes().toString().padStart(2, '0');
  const ampm = hours >= 12 ? 'PM' : 'AM';
  const displayHours = hours % 12 || 12;
  return `${displayHours}:${minutes} ${ampm}`;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const hasCitations = message.citations.length > 0;
  const [showCitations, setShowCitations] = useState(false);

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={isUser
          ? 'max-w-[70%] bg-[#1a1c1f] border border-[#c9a96e30] rounded-xl rounded-br-sm px-4 py-3'
          : 'max-w-[85%] bg-[#111214] border border-[#ffffff0a] rounded-xl rounded-tl-sm py-4 px-5 border-l-2 border-l-[#c9a96e20]'
        }
      >
        {isUser ? (
          <p className="text-[#e8e6e1] text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
        ) : (
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              h1: ({children}) => <h1 className="text-lg font-medium text-[#e8e6e1] mt-4 mb-2">{children}</h1>,
              h2: ({children}) => <h2 className="text-base font-medium text-[#e8e6e1] mt-3 mb-2">{children}</h2>,
              h3: ({children}) => <h3 className="text-sm font-medium text-[#c9a96e] mt-3 mb-1">{children}</h3>,
              p: ({children}) => <p className="text-[#9a9891] text-sm leading-relaxed mb-2">{children}</p>,
              strong: ({children}) => <strong className="text-[#e8e6e1] font-medium">{children}</strong>,
              ul: ({children}) => <ul className="list-disc list-inside space-y-1 mb-2 text-[#9a9891] text-sm">{children}</ul>,
              ol: ({children}) => <ol className="list-decimal list-inside space-y-1 mb-2 text-[#9a9891] text-sm">{children}</ol>,
              li: ({children}) => <li className="text-[#9a9891] text-sm">{children}</li>,
              pre: ({children}) => (
                <pre className="bg-[#17191c] border border-[#ffffff12] rounded-lg p-3 my-2 overflow-x-auto [&_code]:bg-transparent [&_code]:p-0 [&_code]:rounded-none [&_code]:text-[#e8e6e1]">
                  {children}
                </pre>
              ),
              code: ({children}) => (
                <code className="bg-[#17191c] text-[#c9a96e] px-1.5 py-0.5 rounded text-xs font-mono">{children}</code>
              ),
              blockquote: ({children}) => <blockquote className="border-l-2 border-[#c9a96e] pl-3 my-2 text-[#6b6a66] text-sm italic">{children}</blockquote>,
              hr: () => <hr className="border-[#ffffff12] my-3" />,
              table: ({children}) => <table className="w-full text-xs border-collapse my-2">{children}</table>,
              th: ({children}) => <th className="text-left p-2 border border-[#ffffff12] text-[#c9a96e] font-medium">{children}</th>,
              td: ({children}) => <td className="p-2 border border-[#ffffff12] text-[#9a9891]">{children}</td>,
            }}
          >
            {message.content}
          </ReactMarkdown>
        )}

        {!isUser && hasCitations && (
          <button
            type="button"
            onClick={() => setShowCitations((prev) => !prev)}
            className="mt-2 inline-flex items-center gap-1 bg-[#c9a96e15] border border-[#c9a96e40] text-[#c9a96e] text-[10px] font-mono px-2 py-0.5 rounded-full"
          >
            {message.citations.length} source{message.citations.length !== 1 ? 's' : ''}
          </button>
        )}

        {!isUser && hasCitations && showCitations && (
          <CitationCard citations={message.citations} />
        )}

        <div className={`mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
          <time className="font-mono text-[10px] text-[#3d3d3a]">
            {formatTime(message.timestamp)}
          </time>
        </div>
      </div>
    </div>
  );
}
