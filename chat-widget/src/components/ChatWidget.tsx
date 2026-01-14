import { useState, useRef, useMemo } from "preact/hooks";
import { MessageCircle, X, Send, Loader2 } from "lucide-preact";
import { AgentAPI } from "../api/agent";
import { useSession } from "../hooks/useSession";
import { useChat } from "../hooks/useChat";
import { MessageList } from "./MessageList";
import type { WidgetConfig } from "../types";

interface ChatWidgetProps {
  config: WidgetConfig;
}

export function ChatWidget({ config }: ChatWidgetProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [inputValue, setInputValue] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const api = useMemo(
    () => new AgentAPI(config.apiBaseUrl),
    [config.apiBaseUrl]
  );

  const shopifyDomain = config.shopifyDomain || window.location.origin;

  const { userId, sessionId, isInitializing, isNewSession } = useSession(
    api,
    shopifyDomain
  );

  const { messages, isLoading, isLoadingHistory, sendMessage } = useChat(
    api,
    userId,
    sessionId,
    isNewSession
  );

  const handleToggle = () => {
    setIsOpen(!isOpen);
    if (!isOpen) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleSend = () => {
    if (!inputValue.trim() || isLoading) return;
    sendMessage(inputValue);
    setInputValue("");
    console.log("message sent front Preact!");
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSuggestionClick = (suggestion: string) => {
    sendMessage(suggestion);
  };

  return (
    <div class="fixed bottom-4 right-4 z-50 font-sans">
      {/* Chat Window */}
      {isOpen && (
        <div class="absolute bottom-20 right-0 w-[360px] max-w-[calc(100vw-2rem)] h-[500px] max-h-[calc(100vh-8rem)] bg-base-100 rounded-2xl shadow-2xl border border-base-300 flex flex-col overflow-hidden animate-in fade-in slide-in-from-bottom-4 duration-200">
          {/* Header */}
          <div class="flex items-center justify-between px-4 py-3 bg-neutral text-neutral-content">
            <div class="flex items-center gap-2">
              <div class="avatar placeholder">
                <div class="bg-neutral-focus text-neutral-content rounded-full w-8">
                  <MessageCircle size={16} />
                </div>
              </div>
              <span class="font-semibold">Syntra AI</span>
            </div>
            <button
              class="btn btn-ghost btn-sm btn-circle text-neutral-content"
              onClick={handleToggle}
              aria-label="Close chat"
            >
              <X size={20} />
            </button>
          </div>

          {/* Messages */}
          {isInitializing ? (
            <div class="flex-1 flex items-center justify-center">
              <span class="loading loading-spinner loading-md"></span>
            </div>
          ) : (
            <MessageList
              messages={messages}
              isLoading={isLoading}
              isLoadingHistory={isLoadingHistory}
              onSuggestionClick={handleSuggestionClick}
            />
          )}

          {/* Input */}
          <div class="p-3 border-t border-base-300 bg-base-100">
            <div class="flex gap-2">
              <input
                ref={inputRef}
                type="text"
                class="input input-bordered flex-1 focus:outline-none focus:border-neutral"
                placeholder="Ask me anything..."
                value={inputValue}
                onInput={(e) =>
                  setInputValue((e.target as HTMLInputElement).value)
                }
                onKeyDown={handleKeyDown}
                disabled={isLoading || isInitializing}
              />
              <button
                class="btn btn-neutral"
                onClick={handleSend}
                disabled={!inputValue.trim() || isLoading || isInitializing}
                aria-label="Send message"
              >
                {isLoading ? (
                  <Loader2 size={20} class="animate-spin" />
                ) : (
                  <Send size={20} />
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Floating Button */}
      <button
        class="btn btn-neutral btn-circle btn-lg shadow-lg hover:scale-105 transition-transform"
        onClick={handleToggle}
        aria-label={isOpen ? "Close chat" : "Open chat"}
      >
        {isOpen ? <X size={24} /> : <MessageCircle size={24} />}
      </button>
    </div>
  );
}
