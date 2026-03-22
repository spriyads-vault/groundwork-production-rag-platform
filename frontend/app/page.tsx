'use client';

import { useAsk } from '@/hooks/useAsk';
import ChatWindow from '@/components/chat/ChatWindow';
import ChatInput from '@/components/chat/ChatInput';

export default function Home() {
  const { messages, isLoading, sendMessage } = useAsk();

  return (
    <div className="flex flex-col h-full">
      <ChatWindow messages={messages} isLoading={isLoading} onSend={sendMessage} />
      <ChatInput onSend={sendMessage} isLoading={isLoading} />
    </div>
  );
}
