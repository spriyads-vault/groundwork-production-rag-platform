'use client';

export default function TypingIndicator() {
  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] bg-[#111214] border border-[#ffffff0a] rounded-xl rounded-tl-sm py-4 px-5 border-l-2 border-l-[#c9a96e20]">
        <div className="flex items-center gap-1.5">
          <span
            className="w-1 h-1 rounded-full bg-[#c9a96e] animate-pulse-slow"
            style={{ animationDelay: '0s' }}
          />
          <span
            className="w-1 h-1 rounded-full bg-[#c9a96e] animate-pulse-slow"
            style={{ animationDelay: '0.15s' }}
          />
          <span
            className="w-1 h-1 rounded-full bg-[#c9a96e] animate-pulse-slow"
            style={{ animationDelay: '0.3s' }}
          />
        </div>
      </div>
    </div>
  );
}
