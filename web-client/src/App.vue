<template>
  <div class="app">
    <!-- 상단 바 -->
    <header class="topbar">
      <div class="topbar-left">
        <span class="logo">DOORBELL AI</span>
        <span class="badge">TCP + WebSocket + Ollama</span>
      </div>
      <div class="topbar-right">
        <span :class="['dot', { live: isConnected }]"></span>
        <span class="status-text">{{ isConnected ? "Connected" : "Disconnected" }}</span>
      </div>
    </header>

    <!-- 메인 -->
    <main class="main">
      <CameraFeed />
      <ChatPanel
        :messages="messages"
        :isConnected="isConnected"
        @send="sendChat"
      />
    </main>

    <!-- 하단 바 -->
    <footer class="bottombar">
      <div class="ports">
        <span>TCP :9000</span>
        <span>WS :8000</span>
        <span>Ollama :11434</span>
        <span>MJPEG :8080</span>
      </div>
      <span>RPi Camera → TCP → Ollama VLM → WebSocket → Browser</span>
    </footer>
  </div>
</template>

<script setup>
import CameraFeed from "./components/CameraFeed.vue";
import ChatPanel from "./components/ChatPanel.vue";
import { useWebSocket } from "./composables/useWebSocket.js";

const { messages, isConnected, sendChat } = useWebSocket();
</script>

<style>
@import url("https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap");

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: "Noto Sans KR", sans-serif;
  background: #030712;
  color: #e2e8f0;
}

.app {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 상단 */
.topbar {
  padding: 12px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #1e293b;
}

.topbar-left { display: flex; align-items: center; gap: 12px; }

.logo {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, #60a5fa, #a78bfa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.badge {
  font-size: 10px;
  color: #475569;
  font-family: monospace;
  background: #1e293b;
  padding: 3px 8px;
  border-radius: 4px;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: monospace;
  font-size: 11px;
  color: #64748b;
}

.dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #ef4444;
}

.dot.live {
  background: #22c55e;
  box-shadow: 0 0 8px #22c55e88;
}

/* 메인 */
.main {
  flex: 1;
  display: flex;
  gap: 16px;
  padding: 16px;
  min-height: 0;
}

/* 하단 */
.bottombar {
  padding: 8px 24px;
  border-top: 1px solid #1e293b;
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: #334155;
  font-family: monospace;
}

.ports { display: flex; gap: 24px; }
</style>