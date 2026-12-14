
const WS_BASE_URL = "ws://127.0.0.1:8000";

export function connectDashboardSocket(onMessage, onStatusChange) {
  const token = localStorage.getItem("token");

  if (!token) {
    onStatusChange?.("unauthorized");
    return null;
  }

  const socket = new WebSocket(
    `${WS_BASE_URL}/api/ws/dashboard?token=${encodeURIComponent(token)}`
  );

  socket.onopen = () => {
    onStatusChange?.("connected");
  };

  socket.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);
      onMessage?.(message);
    } catch (error) {
      console.error("Invalid WebSocket message:", error);
    }
  };

  socket.onerror = (error) => {
    console.error("WebSocket error:", error);
  };

  socket.onclose = () => {
    onStatusChange?.("disconnected");
  };

  return socket;
}
