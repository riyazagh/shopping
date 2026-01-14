import { useState, useCallback, useEffect } from "preact/hooks";
import { AgentAPI } from "../api/agent";
import type {
  ChatMessage,
  HistoryEvent,
  AgentResponse,
  Product,
} from "../types";

const WELCOME_MESSAGE = "👋 Hi there! How can I help you today?";

export function useChat(
  api: AgentAPI,
  userId: string | null,
  sessionId: string | null,
  isNewSession: boolean
) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [products, setProducts] = useState<Product[]>([]);

  // Load history or show welcome message
  useEffect(() => {
    if (!sessionId || !userId) return;

    const loadInitialMessages = async () => {
      if (isNewSession) {
        // Inject and show welcome message for new sessions
        await api.injectMessage(sessionId, WELCOME_MESSAGE);
        setMessages([
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: WELCOME_MESSAGE,
            timestamp: new Date(),
          },
        ]);
      } else {
        // Load existing history
        setIsLoadingHistory(true);
        const history = await api.getHistory(sessionId);
        const parsed = parseHistory(history);
        setMessages(parsed.messages);
        setProducts(parsed.products);
        setIsLoadingHistory(false);
      }
    };

    loadInitialMessages();
  }, [sessionId, userId, isNewSession, api]);

  const sendMessage = useCallback(
    async (content: string) => {
      console.log("useChat.sendMessage called", {
        userId,
        sessionId,
        content,
        isLoading,
      });
      if (!userId || !sessionId || !content.trim() || isLoading) {
        console.log("Early return - missing:", {
          userId: !userId,
          sessionId: !sessionId,
        });
        return;
      }

      const userMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "user",
        content: content.trim(),
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);

      await api.sendMessage(
        userId,
        sessionId,
        content,
        (response: AgentResponse, newProducts: Product[]) => {
          // Update products cache
          if (newProducts.length) {
            setProducts((prev) => {
              const map = new Map(prev.map((p) => [p.product_id, p]));
              newProducts.forEach((p) => map.set(p.product_id, p));
              return Array.from(map.values());
            });
          }

          // Add assistant message
          const assistantMessage: ChatMessage = {
            id: crypto.randomUUID(),
            role: "assistant",
            content: response.message,
            timestamp: new Date(),
            suggestions: response.suggestions?.payload || [],
            products: matchProducts(response.productComponent?.items, [
              ...products,
              ...newProducts,
            ]),
          };

          setMessages((prev) => [...prev, assistantMessage]);
          setIsLoading(false);
        },
        (error: string) => {
          const errorMessage: ChatMessage = {
            id: crypto.randomUUID(),
            role: "assistant",
            content: error,
            timestamp: new Date(),
          };
          setMessages((prev) => [...prev, errorMessage]);
          setIsLoading(false);
        }
      );
    },
    [userId, sessionId, isLoading, api, products]
  );

  return {
    messages,
    isLoading,
    isLoadingHistory,
    sendMessage,
    products,
  };
}

// Parse history events into chat messages
function parseHistory(events: HistoryEvent[]): {
  messages: ChatMessage[];
  products: Product[];
} {
  const messages: ChatMessage[] = [];
  const products: Product[] = [];

  for (const event of events) {
    if (!event.text) continue;

    if (event.role === "user") {
      messages.push({
        id: crypto.randomUUID(),
        role: "user",
        content: event.text,
        timestamp: new Date(event.timestamp),
      });
    } else if (event.role === "model") {
      try {
        const parsed: AgentResponse = JSON.parse(event.text);
        messages.push({
          id: crypto.randomUUID(),
          role: "assistant",
          content: parsed.message,
          timestamp: new Date(event.timestamp),
          suggestions: parsed.suggestions?.payload || [],
          products: matchProducts(parsed.productComponent?.items, products),
        });
      } catch {
        // Plain text message
        messages.push({
          id: crypto.randomUUID(),
          role: "assistant",
          content: event.text,
          timestamp: new Date(event.timestamp),
        });
      }
    }
  }

  return { messages, products };
}

// Match product titles to product objects
function matchProducts(
  titles: string[] | undefined,
  allProducts: Product[]
): Product[] | undefined {
  if (!titles?.length || !allProducts.length) return undefined;

  return allProducts.filter((p) =>
    titles.some(
      (title) => title.trim().toLowerCase() === p.title.trim().toLowerCase()
    )
  );
}
