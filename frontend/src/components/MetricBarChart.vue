<script setup>
const props = defineProps({
  title: String,
  subtitle: String,
  items: {
    type: Array,
    default: () => [],
  },
  mode: {
    type: String,
    default: 'single',
  },
  maxValue: {
    type: Number,
    default: 0,
  },
  formatter: {
    type: Function,
    default: (value) => String(value ?? '-'),
  },
})

function seriesWidth(value) {
  const max = props.maxValue || 1
  return `${Math.max(6, (Math.abs(value || 0) / max) * 100)}%`
}
</script>

<template>
  <section class="chart-card">
    <div class="chart-head">
      <div>
        <h3>{{ title }}</h3>
        <p v-if="subtitle">{{ subtitle }}</p>
      </div>
      <span class="legend" v-if="mode === 'compare'">
        <i class="secure-dot"></i> 安全
        <i class="plain-dot"></i> 明文
      </span>
    </div>

    <div class="chart-body" v-if="items.length > 0">
      <article v-for="item in items" :key="item.name" class="chart-row">
        <div class="chart-label">
          <strong>{{ item.name }}</strong>
          <span v-if="item.meta">{{ item.meta }}</span>
        </div>

        <template v-if="mode === 'compare'">
          <div class="series-block">
            <label>安全</label>
            <div class="track secure">
              <span :style="{ width: seriesWidth(item.secure) }"></span>
            </div>
            <b>{{ formatter(item.secure) }}</b>
          </div>
          <div class="series-block">
            <label>明文</label>
            <div class="track plain">
              <span :style="{ width: seriesWidth(item.plain) }"></span>
            </div>
            <b>{{ formatter(item.plain) }}</b>
          </div>
        </template>

        <template v-else>
          <div class="series-block">
            <div class="track secure">
              <span :style="{ width: seriesWidth(item.value) }"></span>
            </div>
            <b>{{ formatter(item.value) }}</b>
          </div>
        </template>
      </article>
    </div>
  </section>
</template>

<style scoped>
.chart-card {
  padding: 18px;
  border-radius: 22px;
  background: var(--surface-soft);
}

.chart-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

h3 {
  margin: 0;
  color: var(--ink-title);
}

p,
.chart-label span {
  margin: 8px 0 0;
  color: var(--ink-muted);
  line-height: 1.6;
}

.legend {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--ink-muted);
  font-size: 0.9rem;
}

.secure-dot,
.plain-dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 999px;
}

.secure-dot {
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.plain-dot {
  background: linear-gradient(135deg, #f59e0b, #ea580c);
}

.chart-body {
  display: grid;
  gap: 14px;
  margin-top: 16px;
}

.chart-row {
  display: grid;
  gap: 10px;
}

.chart-label {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: baseline;
}

.chart-label strong,
.series-block b {
  color: var(--ink-strong);
}

.series-block {
  display: grid;
  grid-template-columns: 44px 1fr auto;
  gap: 10px;
  align-items: center;
}

.series-block label {
  color: var(--ink-muted);
  font-size: 0.9rem;
}

.track {
  height: 10px;
  border-radius: 999px;
  background: var(--surface-muted);
  overflow: hidden;
}

.track span {
  display: block;
  height: 100%;
  border-radius: inherit;
}

.track.secure span {
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.track.plain span {
  background: linear-gradient(135deg, #f59e0b, #ea580c);
}
</style>
