<script setup>
import { Lock, Network, ShieldCheck, Split, Unlock } from 'lucide-vue-next'
import { computed } from 'vue'
import EChartCanvas from './EChartCanvas.vue'

const props = defineProps({
  currentTaskBrief: { type: Object, required: true },
  processSteps: { type: Array, default: () => [] },
  running: Boolean,
  activePulseIndex: {
    type: Number,
    default: 1,
  },
})

const methodCards = [
  {
    title: '同态方案',
    value: 'TenSEAL CKKS',
    description: '适合对实数统计量、梯度与矩阵向量做近似加法聚合。',
  },
  {
    title: '安全边界',
    value: '原始样本不出本地',
    description: '参与方只上报加密后的中间结果，不直接暴露明文特征与标签。',
  },
  {
    title: '当前加密对象',
    value: computed(() => props.currentTaskBrief.encryptedObjects),
    description: '展示的是后端当前实现使用的中间量类型，而不是密文本体内容。',
  },
]

const flowNodes = computed(() => [
  { title: '数据切分', icon: Split, state: props.processSteps[0]?.state ?? 'idle' },
  { title: '本地计算', icon: Network, state: props.processSteps[1]?.state ?? 'idle' },
  { title: 'CKKS 加密', icon: Lock, state: props.processSteps[2]?.state ?? 'idle' },
  { title: '密文聚合', icon: ShieldCheck, state: props.processSteps[3]?.state ?? 'idle' },
  { title: '统一解密', icon: Unlock, state: props.processSteps[4]?.state ?? 'idle' },
])

const performanceOption = computed(() => {
  const categories = props.processSteps.slice(1).map((step) => step.title)
  const values = props.processSteps.slice(1).map((step) => step.duration ?? 0)
  return {
    backgroundColor: 'transparent',
    grid: { left: 24, right: 16, top: 20, bottom: 24, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
    },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
    },
    yAxis: {
      type: 'category',
      data: categories,
      axisLabel: { color: '#64748b' },
      axisTick: { show: false },
      axisLine: { show: false },
    },
    series: [
      {
        type: 'bar',
        data: values,
        barWidth: 18,
        itemStyle: {
          borderRadius: [0, 12, 12, 0],
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 1,
            y2: 0,
            colorStops: [
              { offset: 0, color: '#1d4ed8' },
              { offset: 1, color: '#0f766e' },
            ],
          },
        },
      },
    ],
  }
})
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">加密方法</p>
        <h2>CKKS 联合计算链路</h2>
      </div>
    </div>

    <div class="method-grid">
      <article v-for="card in methodCards" :key="card.title">
        <h3>{{ card.title }}</h3>
        <p>{{ typeof card.value === 'string' ? card.value : card.value.value }}</p>
        <span>{{ card.description }}</span>
      </article>
    </div>

    <div class="flowchart">
      <article
        v-for="(node, index) in flowNodes"
        :key="node.title"
        class="flow-node"
        :class="[node.state, { pulse: running && activePulseIndex === index }]"
      >
        <component :is="node.icon" :size="20" />
        <strong>{{ node.title }}</strong>
      </article>
    </div>

    <svg class="flow-arrows" viewBox="0 0 1000 80" preserveAspectRatio="none" aria-hidden="true">
      <defs>
        <marker id="arrow-head" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
          <path d="M0,0 L0,6 L6,3 z" fill="rgba(29, 78, 216, 0.65)" />
        </marker>
      </defs>
      <line v-for="index in 4" :key="index" :x1="index * 190" y1="40" :x2="index * 190 + 110" y2="40" stroke="rgba(29, 78, 216, 0.45)" stroke-width="4" marker-end="url(#arrow-head)" />
    </svg>

    <div class="timeline">
      <article v-for="step in processSteps" :key="step.title" class="timeline-item">
        <div class="timeline-index">{{ step.title }}</div>
        <div class="timeline-content">
          <p>{{ step.detail }}</p>
          <div class="timeline-meta">
            <strong>{{ step.value }}</strong>
          </div>
        </div>
      </article>
    </div>

    <div class="chart-block">
      <h3>阶段耗时图</h3>
      <EChartCanvas :option="performanceOption" :height="280" />
    </div>
  </section>
</template>

<style scoped>
.card {
  padding: 24px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: var(--radius-panel);
  background: var(--surface-card);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(20px);
}

.section-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.section-kicker {
  margin: 0 0 10px;
  color: var(--brand-amber);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

h2,
h3 {
  margin: 0;
  color: var(--ink-title);
}

.method-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.method-grid article {
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-accent);
}

.method-grid p {
  margin: 8px 0 0;
  color: var(--ink-strong);
  font-size: 1rem;
  font-weight: 700;
}

.method-grid span,
.timeline-item p {
  color: var(--ink-body);
  line-height: 1.7;
}

.flowchart {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 16px;
  margin-top: 24px;
}

.flow-node {
  display: grid;
  gap: 10px;
  place-items: center;
  padding: 18px 14px;
  border-radius: 22px;
  background: var(--surface-soft);
  color: var(--ink-muted);
  box-shadow: inset 0 0 0 1px rgba(148, 163, 184, 0.12);
  transition: transform 0.2s ease, box-shadow 0.2s ease, color 0.2s ease;
}

.flow-node strong {
  color: inherit;
}

.flow-node.done,
.flow-node.active {
  color: var(--ink-title);
  box-shadow: inset 0 0 0 1px rgba(29, 78, 216, 0.18);
  background: var(--surface-success);
}

.flow-node.pulse {
  animation: pulse 1s ease-in-out infinite;
}

.flow-arrows {
  width: 100%;
  height: 80px;
  margin: -56px 0 0;
}

.timeline {
  display: grid;
  gap: 14px;
  margin-top: 12px;
}

.timeline-item {
  display: grid;
  grid-template-columns: 110px 1fr;
  gap: 16px;
  padding: 16px 18px;
  border-radius: 18px;
  background: var(--surface-soft);
}

.timeline-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  border-radius: 14px;
  color: #1e3a8a;
  font-weight: 700;
  background: rgba(219, 234, 254, 0.88);
}

.timeline-meta strong {
  color: var(--ink-strong);
}

.chart-block {
  margin-top: 20px;
  padding: 18px;
  border-radius: 22px;
  background: var(--surface-soft);
}

.chart-block h3 {
  margin-bottom: 8px;
}

@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
    box-shadow: inset 0 0 0 1px rgba(29, 78, 216, 0.18), 0 0 0 0 rgba(29, 78, 216, 0.18);
  }
  50% {
    transform: scale(1.03);
    box-shadow: inset 0 0 0 1px rgba(29, 78, 216, 0.18), 0 0 0 12px rgba(29, 78, 216, 0.05);
  }
}

@media (max-width: 900px) {
  .flowchart {
    grid-template-columns: 1fr;
  }

  .flow-arrows {
    display: none;
  }
}

@media (max-width: 760px) {
  .timeline-item {
    grid-template-columns: 1fr;
  }
}
</style>
