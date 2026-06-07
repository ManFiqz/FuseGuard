import { useEffect, useRef } from "react";
import { io } from "socket.io-client";

// Module-level singleton — persists across page navigations
let socket = null;

function getSocket() {
  if (!socket) {
    socket = io("/", {
      reconnectionAttempts: 10,
      reconnectionDelay: 2000,
    });
    socket.on("connect", () => console.log("[Socket.IO] connected", socket.id));
    socket.on("disconnect", (reason) => console.log("[Socket.IO] disconnected:", reason));
  }
  return socket;
}

/**
 * Register Socket.IO event handlers for the lifetime of the calling component.
 * events: { eventName: handlerFn, ... }
 */
export function useSocket(events) {
  const handlersRef = useRef(events);
  handlersRef.current = events;

  useEffect(() => {
    const s = getSocket();
    const bound = Object.entries(handlersRef.current).map(([event, fn]) => {
      const handler = (...args) => fn(...args);
      s.on(event, handler);
      return [event, handler];
    });
    return () => {
      bound.forEach(([event, handler]) => s.off(event, handler));
    };
  }, []); // empty deps — handlers update via ref, no re-subscribe needed
}

/** Call on logout to cleanly close the WebSocket. */
export function disconnectSocket() {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
}
