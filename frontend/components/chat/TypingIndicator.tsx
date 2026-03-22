'use client';

export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-1.5 px-4 py-3">
      <span
        className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse-slow"
        style={{ animationDelay: '0s' }}
      />
      <span
        className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse-slow"
        style={{ animationDelay: '0.15s' }}
      />
      <span
        className="w-1.5 h-1.5 rounded-full bg-accent animate-pulse-slow"
        style={{ animationDelay: '0.3s' }}
      />
      <span className="font-mono text-xs text-text-muted ml-2">Thinking...</span>
    </div>
  );
}
