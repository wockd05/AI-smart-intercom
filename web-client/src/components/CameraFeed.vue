<template>
  <div class="camera-feed">
    <img
      :src="streamUrl"
      alt="실시간 카메라"
      @load="isLive = true"
      @error="onError"
    />

    <div v-if="!isLive" class="placeholder">
      <span>📷</span>
      <p>카메라 연결 대기중...</p>
    </div>

    <div class="hud">
      <div class="status">
        <span :class="['dot', { live: isLive }]"></span>
        {{ isLive ? "LIVE" : "OFFLINE" }}
      </div>
      <span>CAM-01 • RPi</span>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const streamUrl = import.meta.env.VITE_RPI_STREAM_URL;
const isLive = ref(false);

function onError() {
  isLive.value = false;
  setTimeout(() => {
    // 이미지 src 리프레시로 재연결 시도
    isLive.value = false;
  }, 5000);
}
</script>

<style scoped>
.camera-feed {
  flex: 1;
  background: #0a0a0a;
  border-radius: 12px;
  border: 1px solid #1e293b;
  position: relative;
  overflow: hidden;
  min-height: 0;
}

.camera-feed img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #475569;
  background: radial-gradient(ellipse at center, #111827, #030712);
}

.placeholder span {
  font-size: 48px;
  margin-bottom: 12px;
}

.placeholder p {
  font-family: monospace;
  font-size: 13px;
}

.hud {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(to bottom, rgba(0, 0, 0, 0.7), transparent);
  font-family: monospace;
  font-size: 11px;
  color: #94a3b8;
}

.status {
  display: flex;
  align-items: center;
  gap: 6px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ef4444;
}

.dot.live {
  background: #22c55e;
  box-shadow: 0 0 8px #22c55e88;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
</style>