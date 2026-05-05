<script setup>
import { computed } from 'vue'
import { datasetLabel, fieldLabel, strategyLabel } from '../lib/formatters'
import BaseDataTable from './BaseDataTable.vue'
import EChartCanvas from './EChartCanvas.vue'

const props = defineProps({
  activeRecord: { type: Object, default: null },
  currentResult: { type: Object, default: null },
  currentPerformance: { type: Object, default: null },
  formatDate: { type: Function, required: true },
  formatMs: { type: Function, required: true },
  formatNumber: { type: Function, required: true },
})

const hasResult = computed(() => props.currentResult !== null)

const summaryCards = computed(() => {
  const r = props.currentResult
  if (!r) return []
  return [
    { label: '数据集', value: datasetLabel(r.dataset_name) },
    { label: '训练 / 测试', value: `${r.train_rows} / ${r.test_rows}` },
    { label: '参与方', value: `${r.party_count} 方` },
    { label: '训练轮数', value: `${r.rounds} 轮` },
  ]
})

const performanceCards = computed(() => {
  const p = props.currentPerformance
  if (!p) return []
  return [
    { label: '安全训练总耗时', value: p.secure_total_ms },
    { label: '明文对照耗时', value: p.plain_total_ms },
    { label: '本地计算', value: p.local_compute_total_ms },
    { label: '加密', value: p.encryption_total_ms },
    { label: '聚合', value: p.aggregation_total_ms },
    { label: '解密', value: p.decryption_total_ms },
  ]
})

const performanceOption = computed(() => ({
  backgroundColor: 'transparent',
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  grid: { left: 24, right: 20, top: 18, bottom: 24, containLabel: true },
  xAxis: {
    type: 'category',
    data: performanceCards.value.map((item) => item.label),
    axisLabel: { color: '#94a3b8', interval: 0, rotate: 18 },
    axisLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.18)' } },
  },
  yAxis: {
    type: 'value',
    axisLabel: { color: '#94a3b8' },
    splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
  },
  series: [
    {
      type: 'bar',
      data: performanceCards.value.map((item) => item.value),
      barWidth: 22,
      itemStyle: {
        borderRadius: [12, 12, 0, 0],
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#1d4ed8' },
            { offset: 1, color: '#0f766e' },
          ],
        },
      },
    },
  ],
}))

const lossCurveOption = computed(() => {
  const r = props.currentResult
  if (!r || !r.round_losses || r.round_losses.length === 0) return null
  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    grid: { left: 24, right: 20, top: 18, bottom: 24, containLabel: true },
    xAxis: {
      type: 'category',
      data: r.round_losses.map((_, i) => `第 ${i + 1} 轮`),
      axisLabel: { color: '#94a3b8' },
      axisLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.18)' } },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
    },
    series: [
      {
        type: 'line',
        smooth: true,
        symbolSize: 6,
        data: r.round_losses,
        lineStyle: { width: 3, color: '#1d4ed8' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(29, 78, 216, 0.28)' },
              { offset: 1, color: 'rgba(29, 78, 216, 0.02)' },
            ],
          },
        },
        itemStyle: { color: '#0f766e' },
      },
    ],
  }
})

const metricsData = computed(() => {
  const r = props.currentResult
  if (!r?.test_metrics) return []
  const m = r.test_metrics
  const dsName = r.dataset_name ?? ''
  return [
    {
      name: 'MSE（均方误差）',
      secure: m.mse.secure_value,
      plain: m.mse.plain_value,
      error: m.mse.absolute_error,
    },
    {
      name: 'RMSE（均方根误差）',
      secure: m.rmse.secure_value,
      plain: m.rmse.plain_value,
      error: m.rmse.absolute_error,
    },
    {
      name: 'MAE（平均绝对误差）',
      secure: m.mae.secure_value,
      plain: m.mae.plain_value,
      error: m.mae.absolute_error,
    },
    {
      name: 'R²（决定系数）',
      secure: m.r2.secure_value,
      plain: m.r2.plain_value,
      error: m.r2.absolute_error,
    },
  ]
})

const metricsChartOption = computed(() => {
  if (metricsData.value.length === 0) return null
  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { top: 0, textStyle: { color: '#94a3b8' } },
    grid: { left: 24, right: 16, top: 40, bottom: 24, containLabel: true },
    xAxis: {
      type: 'category',
      data: metricsData.value.map((m) => m.name),
      axisLabel: { color: '#94a3b8', interval: 0, rotate: 12 },
      axisLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.18)' } },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
    },
    series: [
      {
        name: '联邦模型',
        type: 'bar',
        barWidth: 18,
        data: metricsData.value.map((m) => m.secure),
        itemStyle: { color: '#1d4ed8', borderRadius: 8 },
      },
      {
        name: '集中式模型',
        type: 'bar',
        barWidth: 18,
        data: metricsData.value.map((m) => m.plain),
        itemStyle: { color: '#f59e0b', borderRadius: 8 },
      },
    ],
  }
})

const coefficientsData = computed(() => {
  const r = props.currentResult
  if (!r?.coefficients) return []
  const dsName = r.dataset_name ?? ''
  const entries = Object.entries(r.coefficients).map(([name, comp]) => ({
    name: fieldLabel(dsName, name),
    rawName: name,
    secure: comp.secure_value,
    plain: comp.plain_value,
    error: comp.absolute_error,
  }))
  const intercept = r.intercept
  if (intercept) {
    entries.unshift({
      name: '截距（bias）',
      rawName: 'intercept',
      secure: intercept.secure_value,
      plain: intercept.plain_value,
      error: intercept.absolute_error,
    })
  }
  return entries
})

const metricsColumns = [
  { key: 'name', label: '指标' },
  { key: 'secure', label: '联邦模型' },
  { key: 'plain', label: '集中式模型' },
  { key: 'error', label: '绝对误差' },
]

const metricsTableRows = computed(() =>
  metricsData.value.map((m) => ({
    name: m.name,
    secure: props.formatNumber(m.secure),
    plain: props.formatNumber(m.plain),
    error: props.formatNumber(m.error, 10),
  })),
)

const coeffColumns = [
  { key: 'name', label: '参数' },
  { key: 'secure', label: '联邦模型' },
  { key: 'plain', label: '集中式模型' },
  { key: 'error', label: '绝对误差' },
]

const coeffTableRows = computed(() =>
  coefficientsData.value.map((c) => ({
    name: c.name,
    secure: props.formatNumber(c.secure),
    plain: props.formatNumber(c.plain),
    error: props.formatNumber(c.error, 10),
  })),
)

const comparisonCards = computed(() =>
  coefficientsData.value.slice(0, 8).map((row) => {
    const base = Math.max(Math.abs(row.secure), Math.abs(row.plain), 1)
    return {
      name: row.name,
      secure: row.secure,
      plain: row.plain,
      error: row.error,
      secureWidth: `${Math.max(10, (Math.abs(row.secure) / base) * 100)}%`,
      plainWidth: `${Math.max(10, (Math.abs(row.plain) / base) * 100)}%`,
    }
  }),
)
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">训练结果</p>
        <h2>{{ hasResult ? 'FedAvg 联邦训练结果' : '等待训练运行' }}</h2>
      </div>
      <span class="status-pill" v-if="activeRecord">实验编号 {{ activeRecord.experiment_id }}</span>
    </div>

    <template v-if="hasResult">
      <div class="summary-grid">
        <article v-for="card in summaryCards" :key="card.label">
          <span>{{ card.label }}</span>
          <strong>{{ card.value }}</strong>
        </article>
      </div>

      <div class="chart-grid" v-if="performanceCards.length > 0 || lossCurveOption">
        <section class="chart-panel" v-if="performanceCards.length > 0">
          <h3>阶段耗时图</h3>
          <p>展示联邦训练流程中各阶段的耗时分布。</p>
          <EChartCanvas :option="performanceOption" :height="300" />
        </section>

        <section class="chart-panel" v-if="lossCurveOption">
          <h3>训练损失曲线</h3>
          <p>每轮训练结束后全局模型在训练集上的 MSE 损失。</p>
          <EChartCanvas :option="lossCurveOption" :height="300" />
        </section>
      </div>

      <div class="chart-grid" v-if="metricsChartOption">
        <section class="chart-panel full-width">
          <h3>测试集指标对比</h3>
          <p>联邦模型与集中式明文模型在测试集上的回归指标对比。</p>
          <EChartCanvas :option="metricsChartOption" :height="320" />
        </section>
      </div>

      <div class="table-block" v-if="metricsTableRows.length > 0">
        <h3>测试集回归指标</h3>
        <BaseDataTable :columns="metricsColumns" :rows="metricsTableRows" />
      </div>

      <div v-if="comparisonCards.length > 0" class="comparison-grid">
        <article v-for="item in comparisonCards" :key="item.name" class="comparison-card">
          <div class="comparison-head">
            <strong>{{ item.name }}</strong>
            <span>误差 {{ formatNumber(item.error, 10) }}</span>
          </div>
          <div class="comparison-row">
            <label>联邦</label>
            <div class="comparison-track secure">
              <span :style="{ width: item.secureWidth }"></span>
            </div>
            <b>{{ formatNumber(item.secure) }}</b>
          </div>
          <div class="comparison-row">
            <label>明文</label>
            <div class="comparison-track plain">
              <span :style="{ width: item.plainWidth }"></span>
            </div>
            <b>{{ formatNumber(item.plain) }}</b>
          </div>
        </article>
      </div>

      <div class="table-block" v-if="coeffTableRows.length > 0">
        <h3>模型参数对比</h3>
        <BaseDataTable :columns="coeffColumns" :rows="coeffTableRows" />
      </div>
    </template>

    <div v-else class="empty-state">
      <strong>这里会展示联邦训练结果</strong>
      <p>运行一次 FedAvg 联邦训练后，这里将同步展示训练损失曲线、测试集指标对比、模型参数对比以及耗时分布。</p>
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

h3 {
  margin-top: 18px;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 14px;
  border-radius: 999px;
  color: #92400e;
  background: rgba(251, 191, 36, 0.18);
  font-size: 0.9rem;
  font-weight: 600;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.summary-grid article,
.comparison-card {
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-accent);
}

.summary-grid span,
.comparison-head span,
.chart-panel p {
  color: var(--ink-muted);
}

.summary-grid strong {
  display: block;
  margin-top: 10px;
  color: var(--ink-strong);
  font-size: 1.1rem;
}

.chart-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  margin-top: 18px;
}

.chart-panel {
  padding: 18px;
  border-radius: 22px;
  background: var(--surface-soft);
}

.chart-panel.full-width {
  grid-column: 1 / -1;
}

.chart-panel p {
  margin: 8px 0 10px;
  line-height: 1.6;
}

.comparison-head,
.comparison-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.comparison-head strong,
.comparison-row b {
  color: var(--ink-strong);
}

.comparison-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.comparison-row {
  margin-top: 12px;
}

.comparison-row label {
  min-width: 36px;
  color: var(--ink-muted);
}

.comparison-track {
  flex: 1;
  height: 10px;
  border-radius: 999px;
  background: var(--surface-muted);
  overflow: hidden;
}

.comparison-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
}

.comparison-track.secure span {
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.comparison-track.plain span {
  background: linear-gradient(135deg, #f59e0b, #ea580c);
}

.table-block {
  margin-top: 18px;
}

.empty-state {
  margin-top: 18px;
  padding: 24px;
  border-radius: 20px;
  background: var(--surface-accent-alt);
}

.empty-state strong {
  color: var(--ink-title);
}

.empty-state p {
  margin: 10px 0 0;
  color: var(--ink-body);
  line-height: 1.7;
}

@media (max-width: 1120px) {
  .chart-grid {
    grid-template-columns: 1fr;
  }
}
</style>
