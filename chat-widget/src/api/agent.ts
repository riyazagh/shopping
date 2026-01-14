import type {
  SessionRequest,
  SessionResponse,
  HistoryEvent,
  MessageRequest,
  AgentResponse,
  Product,
} from "../types";

export class AgentAPI {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl.replace(/\/$/, ""); // Remove trailing slash
  }

  async createSession(
    userId: string,
    req: SessionRequest
  ): Promise<string | null> {
    try {
      const response = await fetch(
        `${this.baseUrl}/sessions?user_id=${encodeURIComponent(userId)}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(req),
        }
      );

      if (!response.ok) throw new Error("Failed to create session");

      const data: SessionResponse = await response.json();
      return data.session_id;
    } catch (error) {
      console.error("[AgentAPI] createSession error:", error);
      return null;
    }
  }

  async getLatestSession(userId: string): Promise<string | null> {
    try {
      const response = await fetch(
        `${this.baseUrl}/sessions/${encodeURIComponent(userId)}/latest`,
        { method: "GET", headers: { "Content-Type": "application/json" } }
      );

      if (response.status === 204) return null;
      if (!response.ok) return null;

      const data: SessionResponse = await response.json();
      return data?.session_id || null;
    } catch (error) {
      console.debug("[AgentAPI] getLatestSession error:", error);
      return null;
    }
  }

  async getHistory(sessionId: string): Promise<HistoryEvent[]> {
    try {
      const response = await fetch(
        `${this.baseUrl}/sessions/${encodeURIComponent(sessionId)}/history`,
        { method: "GET", headers: { "Content-Type": "application/json" } }
      );

      if (!response.ok) throw new Error("Failed to get history");

      return await response.json();
    } catch (error) {
      console.error("[AgentAPI] getHistory error:", error);
      return [];
    }
  }

  async sendMessage(
    userId: string,
    sessionId: string,
    message: string,
    onEvent: (response: AgentResponse, products: Product[]) => void,
    onError: (error: string) => void
  ): Promise<void> {
    try {
      console.log("Here in sendMessage function!");
      const response = await fetch(
        `${this.baseUrl}/chat/${encodeURIComponent(
          sessionId
        )}?user_id=${encodeURIComponent(userId)}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message } as MessageRequest),
        }
      );

      if (!response.ok || !response.body) {
        throw new Error("Failed to send message");
      }
      console.log("message sent to server from frontend!");
      console.log("response", response);

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";
      let latestProducts: Product[] = [];

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");

        for (let i = 0; i < lines.length - 1; i++) {
          const line = lines[i].trim();
          if (line.startsWith("data:")) {
            const rawEvent = line.replace(/^data:\s*/, "");
            try {
              const parsedEvent = JSON.parse(rawEvent);

              // Handle product search results
              parsedEvent.content?.parts?.forEach((part: any) => {
                if (part.function_response?.name === "search_shop_catalog") {
                  try {
                    const productContent =
                      part.function_response.response.content[0].text;
                    const parsed = JSON.parse(productContent);
                    if (parsed.products?.length) {
                      latestProducts = [...latestProducts, ...parsed.products];
                    }
                  } catch (e) {
                    // Ignore parse errors
                  }
                }

                // Handle final response
                if (part.function_call?.name === "set_model_response") {
                  onEvent(
                    part.function_call.args as AgentResponse,
                    latestProducts
                  );
                }
              });
            } catch (e) {
              // Ignore parse errors for individual events
            }
          }
        }

        buffer = lines[lines.length - 1];
      }
    } catch (error) {
      console.error("[AgentAPI] sendMessage error:", error);
      onError("Failed to get a response. Please try again.");
    }
  }

  async injectMessage(sessionId: string, message: string): Promise<boolean> {
    try {
      const response = await fetch(
        `${this.baseUrl}/chat/${encodeURIComponent(sessionId)}/inject`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message } as MessageRequest),
        }
      );

      return response.ok;
    } catch (error) {
      console.error("[AgentAPI] injectMessage error:", error);
      return false;
    }
  }

  async getCartId(): Promise<string | null> {
    try {
      const response = await fetch("/cart.js");
      const data = await response.json();
      return data.token || null;
    } catch {
      return null;
    }
  }

  async ensureCartId(): Promise<string | null> {
    let cartId = await this.getCartId();

    if (!cartId || !cartId.includes("?key=")) {
      // Need to initialize cart by adding a zero-quantity item
      try {
        const productsResponse = await fetch("/products.json?limit=1");
        const productsData = await productsResponse.json();
        const variantId = productsData.products[0]?.variants[0]?.id;

        if (variantId) {
          await fetch("/cart/add.js", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ items: [{ id: variantId, quantity: 0 }] }),
          });
          cartId = await this.getCartId();
        }
      } catch {
        // Ignore cart initialization errors
      }
    }

    return cartId;
  }
}
