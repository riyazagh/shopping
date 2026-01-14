import { useState, useEffect, useCallback } from "preact/hooks";
import { AgentAPI } from "../api/agent";

const STORAGE_KEYS = {
  USER_ID: "syntraChatUserId",
  SESSION_ID: "syntraChatSessionId",
} as const;

export function useSession(api: AgentAPI, shopifyDomain: string) {
  const [userId, setUserId] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isInitializing, setIsInitializing] = useState(true);
  const [isNewSession, setIsNewSession] = useState(false);

  // Load or create user ID
  useEffect(() => {
    let storedUserId = localStorage.getItem(STORAGE_KEYS.USER_ID);
    if (!storedUserId) {
      storedUserId = `user-${crypto.randomUUID()}`;
      localStorage.setItem(STORAGE_KEYS.USER_ID, storedUserId);
    }
    setUserId(storedUserId);
  }, []);

  // Initialize session once we have userId
  useEffect(() => {
    if (!userId) return;

    const initSession = async () => {
      setIsInitializing(true);

      // Check for existing session in storage
      let existingSessionId = sessionStorage.getItem(STORAGE_KEYS.SESSION_ID);

      if (!existingSessionId) {
        // Try to get latest session from server
        existingSessionId = await api.getLatestSession(userId);
      }

      if (existingSessionId) {
        setSessionId(existingSessionId);
        sessionStorage.setItem(STORAGE_KEYS.SESSION_ID, existingSessionId);
        setIsNewSession(false);
      } else {
        // Create new session
        const cartId = await api.ensureCartId();
        if (cartId) {
          const newSessionId = await api.createSession(userId, {
            cart_id: cartId,
            shopify_domain: shopifyDomain,
          });
          if (newSessionId) {
            setSessionId(newSessionId);
            sessionStorage.setItem(STORAGE_KEYS.SESSION_ID, newSessionId);
            setIsNewSession(true);
          }
        }
      }

      setIsInitializing(false);
    };

    initSession();
  }, [userId, api, shopifyDomain]);

  const clearSession = useCallback(() => {
    sessionStorage.removeItem(STORAGE_KEYS.SESSION_ID);
    setSessionId(null);
    setIsNewSession(false);
  }, []);

  return {
    userId,
    sessionId,
    isInitializing,
    isNewSession,
    clearSession,
  };
}
