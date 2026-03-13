/**
 * useWebSocket.js - WebSocket 연결 관리
 * ChatPanel.vue가 기대하는 형식:
 *   msg.type: 'doorbell' | 'ai' | 'user' | 'buzzer' | 'tts'
 *   msg.timestamp: "HH:MM:SS" 문자열
 *   msg.text, msg.risk, msg.warning
 */

import { ref, onMounted, onUnmounted } from "vue";

function now() {
  return new Date().toLocaleTimeString("ko-KR", { hour12: false });
}

export function useWebSocket() {
  const wsUrl = import.meta.env.VITE_WS_URL || "ws://localhost:8000";
  const messages = ref([]);
  const isConnected = ref(false);
  let ws = null;
  let reconnectTimer = null;

  function connect() {
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      isConnected.value = true;
      console.log("[WS] 연결됨");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log("[WS] 수신:", data);

        switch (data.type) {
          case "doorbell":
            messages.value.push({
              type: "doorbell",
              timestamp: now(),
            });
            break;

          case "loading":
            // 로딩 표시는 별도 상태로 관리하거나 무시
            break;

          case "analysis":
            // ChatPanel은 type='ai' + msg.risk 로 AnalysisCard 표시
            messages.value.push({
              type: "ai",
              text: data.description || data.summary || "",
              risk: data.risk || "low",
              warning: data.summary || "",
              timestamp: now(),
            });
            break;

          case "analysis_text":
            // JSON 파싱 실패한 경우 텍스트만 표시
            messages.value.push({
              type: "ai",
              text: data.text,
              timestamp: now(),
            });
            break;

          case "chat_reply":
            messages.value.push({
              type: "ai",
              text: data.text,
              timestamp: now(),
            });
            break;

          case "buzzer_fired":
            messages.value.push({
              type: "buzzer",
              text: data.text,
              reply: data.reply,
              timestamp: now(),
            });
            break;

          case "door_opened":
            messages.value.push({
              type: "door",
              text: data.text,
              reply: data.reply,
              timestamp: now(),
            });
            break;

          case "error":
            messages.value.push({
              type: "ai",
              text: `⚠️ ${data.text}`,
              timestamp: now(),
            });
            break;
        }
      } catch (e) {
        console.error("[WS] 파싱 에러:", e);
      }
    };

    ws.onclose = () => {
      isConnected.value = false;
      console.log("[WS] 연결 해제, 3초 후 재연결...");
      reconnectTimer = setTimeout(connect, 3000);
    };

    ws.onerror = (err) => {
      console.error("[WS] 에러:", err);
    };
  }

  function sendChat(text) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: "chat", text }));
      messages.value.push({
        type: "user",
        text,
        timestamp: now(),
      });
    }
  }

  onMounted(connect);
  onUnmounted(() => {
    if (reconnectTimer) clearTimeout(reconnectTimer);
    if (ws) ws.close();
  });

  return { messages, isConnected, sendChat };
}