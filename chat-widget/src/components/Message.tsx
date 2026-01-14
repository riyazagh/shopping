import type { ChatMessage } from "../types";
import { ProductCard } from "./ProductCard";

interface MessageProps {
  message: ChatMessage;
  isLoading?: boolean;
  onSuggestionClick?: (suggestion: string) => void;
}

export function Message({
  message,
  isLoading,
  onSuggestionClick,
}: MessageProps) {
  const isUser = message.role === "user";

  // Format message content (bold, links)
  const formatContent = (content: string) => {
    let formatted = content
      // Links: [text](url)
      .replace(
        /\[([^\]]+)\]\(([^)]+)\)/g,
        '<a href="$2" target="_blank" rel="noopener noreferrer" class="link link-primary">$1</a>'
      )
      // Bold: **text**
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      // Newlines
      .replace(/\\n/g, "<br />");

    return formatted;
  };

  return (
    <div class={`chat ${isUser ? "chat-end" : "chat-start"}`}>
      <div
        class={`chat-bubble ${
          isUser
            ? "bg-neutral text-neutral-content"
            : "bg-base-200 text-base-content"
        }`}
      >
        <div
          class="prose prose-sm max-w-none"
          dangerouslySetInnerHTML={{ __html: formatContent(message.content) }}
        />

        {/* Product cards */}
        {message.products?.map((product) => (
          <ProductCard
            key={product.product_id}
            product={product}
            disabled={isLoading}
          />
        ))}
      </div>

      {/* Suggestions */}
      {message.suggestions && message.suggestions.length > 0 && !isLoading && (
        <div class="chat-footer mt-2 flex flex-col gap-1">
          {message.suggestions.map((suggestion, idx) => (
            <button
              key={idx}
              class="btn btn-sm btn-outline btn-neutral text-left justify-start h-auto py-2 whitespace-normal"
              onClick={() => onSuggestionClick?.(suggestion)}
            >
              {suggestion}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
