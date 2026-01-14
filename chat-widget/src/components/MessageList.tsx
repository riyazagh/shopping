import { useRef, useEffect } from "preact/hooks";
import type { ChatMessage } from "../types";
import { Message } from "./Message";
import { TypingIndicator } from "./TypingIndicator";

interface MessageListProps {
  messages: ChatMessage[];
  isLoading: boolean;
  isLoadingHistory: boolean;
  onSuggestionClick: (suggestion: string) => void;
}

export function MessageList({
  messages,
  isLoading,
  isLoadingHistory,
  onSuggestionClick,
}: MessageListProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  if (isLoadingHistory) {
    return (
      <div class="flex-1 flex items-center justify-center">
        <span class="loading loading-spinner loading-md"></span>
      </div>
    );
  }

  return (
    <div ref={containerRef} class="flex-1 overflow-y-auto p-4 space-y-2">
      {messages.map((message) => (
        <Message
          key={message.id}
          message={message}
          isLoading={isLoading}
          onSuggestionClick={onSuggestionClick}
        />
      ))}
      {isLoading && <TypingIndicator />}
    </div>
  );
}
