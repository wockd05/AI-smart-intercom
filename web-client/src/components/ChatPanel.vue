<template>
  <div class="chat-panel">
    <!-- 헤더 -->
    <div class="chat-header">
      <div class="header-left">
        <div class="chat-icon">🤖</div>
        <div>
          <div class="title">AI 인터폰</div>
          <div class="subtitle">qwen3.5 · {{ isConnected ? "연결됨" : "연결 끊김" }}</div>
        </div>
      </div>
    </div>

    <!-- 메시지 목록 -->
    <div class="messages" ref="messagesRef">
      <div class="msg-system">── 시스템 시작됨 ──</div>

      <template v-for="(msg, i) in messages" :key="i">
        <!-- 초인종 -->
        <div v-if="msg.type === 'doorbell'" class="msg-doorbell">
          🔔
          <div>
            <div class="doorbell-title">초인종이 울렸습니다</div>
            <div class="doorbell-time">{{ msg.timestamp }} · AI 분석중...</div>
          </div>
        </div>

        <!-- AI 분석 결과 -->
        <div v-else-if="msg.type === 'ai'" class="msg-ai">
          <div class="avatar">🤖</div>
          <div class="bubble">
            <AnalysisCard v-if="msg.risk" :analysis="{
              description: msg.text,
              risk: msg.risk,
              warning: msg.warning,
              purpose: ''
            }" />
            <div v-else class="text">{{ msg.text }}</div>
            <div class="time">{{ msg.timestamp }}</div>
          </div>
        </div>

        <!-- 사용자 채팅 -->
        <div v-else-if="msg.type === 'user'" class="msg-user">
          <div class="bubble">
            <div class="text">{{ msg.text }}</div>
            <div class="time">{{ msg.timestamp }}</div>
          </div>
        </div>

        <!-- 부저 경고음 알림 -->
        <div v-else-if="msg.type === 'buzzer'" class="msg-buzzer">
          <div class="buzzer-icon">🔊</div>
          <div class="buzzer-body">
            <div class="buzzer-title">경고음을 울렸습니다</div>
            <div v-if="msg.reply" class="buzzer-reply">{{ msg.reply }}</div>
            <div class="buzzer-time">{{ msg.timestamp }}</div>
          </div>
        </div>

        <!-- 문 열림 알림 -->
        <div v-else-if="msg.type === 'door'" class="msg-door">
          <div class="door-icon">🚪</div>
          <div class="door-body">
            <div class="door-title">{{ msg.text }}</div>
            <div class="door-time">{{ msg.timestamp }}</div>
          </div>
        </div>

        <!-- TTS 알림 -->
        <div v-else-if="msg.type === 'tts'" class="msg-tts">
          {{ msg.text }}
        </div>
      </template>

      <div ref="bottomRef"></div>
    </div>

    <!-- 입력 -->
    <div class="chat-input">
      <input
        v-model="input"
        @keydown.enter="send"
        placeholder="방문자에게 말하기... (예: 나가라고 해줘)"
      />
      <button @click="send">↑</button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from "vue";
import AnalysisCard from "./AnalysisCard.vue";

const props = defineProps({
  messages: Array,
  isConnected: Boolean,
});

const emit = defineEmits(["send"]);
const input = ref("");
const bottomRef = ref(null);

function send() {
  if (!input.value.trim()) return;
  emit("send", input.value.trim());
  input.value = "";
}

watch(
  () => props.messages.length,
  async () => {
    await nextTick();
    bottomRef.value?.scrollIntoView({ behavior: "smooth" });
  }
);
</script>

<style scoped>
.chat-panel {
  width: 380px;
  display: flex;
  flex-direction: column;
  background: #0f172a;
  border-radius: 12px;
  border: 1px solid #1e293b;
  overflow: hidden;
}

.chat-header {
  padding: 14px 18px;
  border-bottom: 1px solid #1e293b;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chat-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
}

.title { font-size: 14px; font-weight: 600; color: #e2e8f0; }
.subtitle { font-size: 11px; color: #64748b; font-family: monospace; }

/* 메시지 영역 */
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.messages::-webkit-scrollbar { width: 4px; }
.messages::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }

.msg-system {
  text-align: center;
  font-size: 11px;
  color: #475569;
  font-family: monospace;
}

.msg-doorbell {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(30, 58, 95, 0.15), rgba(59, 130, 246, 0.15));
  border: 1px solid #1e3a5f;
  border-radius: 10px;
  font-size: 20px;
}

.doorbell-title { font-size: 13px; font-weight: 600; color: #60a5fa; }
.doorbell-time { font-size: 11px; color: #64748b; margin-top: 2px; }

.msg-ai {
  display: flex;
  gap: 10px;
}

.avatar {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  flex-shrink: 0;
}

.msg-ai .bubble {
  background: #1e293b;
  border-radius: 4px 12px 12px 12px;
  padding: 10px 14px;
  max-width: 85%;
}

.msg-user {
  display: flex;
  justify-content: flex-end;
}

.msg-user .bubble {
  background: linear-gradient(135deg, #2563eb, #3b82f6);
  border-radius: 12px 4px 12px 12px;
  padding: 10px 14px;
  max-width: 85%;
}

.msg-user .text { color: #fff; }
.msg-user .time { color: #93c5fd; text-align: right; }

.text { font-size: 13px; color: #cbd5e1; line-height: 1.6; }
.time { font-size: 10px; color: #475569; margin-top: 6px; font-family: monospace; }

/* 부저 경고음 알림 */
.msg-buzzer {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(239, 68, 68, 0.1));
  border: 1px solid #92400e;
  border-radius: 10px;
}

.buzzer-icon {
  font-size: 20px;
  flex-shrink: 0;
  margin-top: 1px;
}

.buzzer-title {
  font-size: 13px;
  font-weight: 600;
  color: #fbbf24;
}

.buzzer-reply {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 4px;
  line-height: 1.5;
}

.buzzer-time {
  font-size: 10px;
  color: #475569;
  margin-top: 4px;
  font-family: monospace;
}

.msg-tts {
  padding: 10px 14px;
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid #92400e;
  border-radius: 10px;
  font-size: 12px;
  color: #fbbf24;
}

/* 문 열림 알림 */
.msg-door {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.1), rgba(16, 185, 129, 0.1));
  border: 1px solid #166534;
  border-radius: 10px;
}

.door-icon {
  font-size: 20px;
  flex-shrink: 0;
  margin-top: 1px;
}

.door-title {
  font-size: 13px;
  font-weight: 600;
  color: #4ade80;
}

.door-time {
  font-size: 10px;
  color: #475569;
  margin-top: 4px;
  font-family: monospace;
}

/* 입력 */
.chat-input {
  padding: 12px;
  border-top: 1px solid #1e293b;
  display: flex;
  gap: 8px;
}

.chat-input input {
  flex: 1;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 8px;
  padding: 10px 14px;
  color: #e2e8f0;
  font-size: 13px;
  outline: none;
}

.chat-input input:focus { border-color: #3b82f6; }

.chat-input button {
  background: linear-gradient(135deg, #2563eb, #3b82f6);
  border: none;
  border-radius: 8px;
  padding: 0 16px;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.chat-input button:hover { opacity: 0.85; }
</style>