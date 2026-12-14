
const WS_BASE_URL = "ws://127.0.0.1:8000";

export function connectDashboardSocket(onMessage, onStatusChange) {
  const token = localStorage.getItem("token");

  if (!token) {
    console.error("WebSocket: JWT token not found");
    onStatusChange?.("unauthorized");
    return null;
  }

  console.log("WebSocket: Connecting...");

  const socket = new WebSocket(
    `${WS_BASE_URL}/api/ws/dashboard?token=${encodeURIComponent(token)}`
  );

  socket.onopen = () => {
    console.log("WebSocket: Connection established");
    onStatusChange?.("connected");
  };

  socket.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);

      console.log("WebSocket message received:", message);

      onMessage?.(message);
    } catch (error) {
      console.error("Invalid WebSocket message:", error);
    }
  };

  socket.onerror = (error) => {
    console.error("WebSocket connection error:", error);
  };

  socket.onclose = (event) => {
    console.error("WebSocket connection closed:", {
      code: event.code,
      reason: event.reason,
      wasClean: event.wasClean,
    });

    onStatusChange?.("disconnected");
  };

  return socket;
}
