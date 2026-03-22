'use client';

import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import CitationCard from '@/components/chat/CitationCard';
import type { Message } from '@/lib/types';

interface MessageBubbleProps {
  message: Message;
}

function formatTime(date: Date): string {
  const hours = date.getHours().toString().padStart(2, '0');
  const minutes = date.getMinutes().toString().padStart(2, '0');
  return `${hours}:${minutes}`;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const hasCitations = message.citations.length > 0;

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[70%] rounded-lg px-4 py-3 ${
          isUser
            ? 'bg-accent/15 text-text-primary rounded-br-sm'
            : 'bg-bg-elevated shadow-elevated rounded-bl-sm'
        }`}
      >
        {isUser ? (
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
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

        {!isUser && hasCitations && <CitationCard citations={message.citations} />}

        <div className="flex items-center gap-2 mt-1">
          <time className="font-mono text-[10px] text-text-muted block">
            {formatTime(message.timestamp)}
          </time>
          {!isUser && hasCitations && (
            <span className="font-mono text-xs bg-accent/10 text-accent px-1.5 py-0.5 rounded">
              {message.citations.length} source{message.citations.length !== 1 ? 's' : ''}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
