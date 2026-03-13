<template>
  <div v-if="analysis" :class="['analysis-card', `risk-${analysis.risk}`]">
    <div class="header">
      <span class="icon">{{ riskIcon }}</span>
      <span class="risk-badge">{{ riskLabel }}</span>
    </div>
    <p class="desc">{{ analysis.description }}</p>
    <p class="purpose">📦 추정: {{ analysis.purpose }}</p>
    <p v-if="analysis.warning" class="warning">⚠️ {{ analysis.warning }}</p>
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  analysis: Object,
});

const riskIcon = computed(() => {
  const icons = { low: "✅", medium: "⚠️", high: "🚨" };
  return icons[props.analysis?.risk] || "❓";
});

const riskLabel = computed(() => {
  const labels = { low: "안전", medium: "주의", high: "위험" };
  return labels[props.analysis?.risk] || "불명";
});
</script>

<style scoped>
.analysis-card {
  padding: 14px;
  border-radius: 10px;
  margin-bottom: 8px;
}

.risk-low {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid #166534;
}

.risk-medium {
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid #92400e;
}

.risk-high {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid #991b1b;
  animation: alert-pulse 1s infinite;
}

@keyframes alert-pulse {
  0%, 100% { border-color: #991b1b; }
  50% { border-color: #ef4444; }
}

.header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.icon { font-size: 18px; }

.risk-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.risk-low .risk-badge { background: #166534; color: #86efac; }
.risk-medium .risk-badge { background: #92400e; color: #fde68a; }
.risk-high .risk-badge { background: #991b1b; color: #fca5a5; }

.desc {
  font-size: 13px;
  color: #e2e8f0;
  line-height: 1.6;
  margin-bottom: 6px;
}

.purpose {
  font-size: 12px;
  color: #94a3b8;
}

.warning {
  font-size: 12px;
  color: #fbbf24;
  margin-top: 6px;
}
</style>