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
  taskLabel: { type: Function, required: true },
})

const resultKind = computed(() => {
  const result = props.currentResult
  if (!result) return 'none'
  if (result.metric && result.features && !Array.isArray(result.features)) return 'stats'
  if (result.metric && result.buckets) return 'frequency'
  if (result.metric === 'pearson') return 'correlation'
  if (result.coefficients) return 'regression'
  return 'none'
})

const resultSummary = computed(() => {
  const result = props.currentResult
  if (!result) return []
  const dsName = props.activeRecord?.dataset_name ?? ''
  if (result.metric && result.features) {
    return Object.entries(result.features).map(([name, value]) => ({ name: fieldLabel(dsName, name), rawName: name, ...value }))
  }
  if (result.metric && result.buckets) {
    return Object.entries(result.buckets).map(([name, value]) => ({ name: fieldLabel(dsName, name), rawName: name, ...value }))
  }
  if (result.coefficients) {
    return Object.entries(result.coefficients).map(([name, value]) => ({ name: fieldLabel(dsName, name), rawName: name, ...value }))
  }
  return []
})

const metricSummary = computed(() => {
  const metrics = props.currentResult?.metrics
  const dsName = props.activeRecord?.dataset_name ?? ''
  return metrics ? Object.entries(metrics).map(([name, value]) => ({ name: fieldLabel(dsName, name), rawName: name, ...value })) : []
})

const performanceCards = computed(() => {
  const performance = props.currentPerformance
  if (!performance) return []
  return [
    { label: '安全计算总耗时', value: performance.secure_total_ms },
    { label: '明文对照耗时', value: performance.plain_total_ms },
    { label: '本地计算', value: performance.local_compute_total_ms },
    { label: '加密', value: performance.encryption_total_ms },
    { label: '聚合', value: performance.aggregation_total_ms },
    { label: '解密', value: performance.decryption_total_ms },
  ]
})

const comparisonCards = computed(() => {
  return resultSummary.value
    .map((row) => {
      const secure = row.secure_value ?? row.secure_count ?? 0
      const plain = row.plain_value ?? row.plain_count ?? 0
      const error = row.absolute_error ?? 0
      const base = Math.max(Math.abs(secure), Math.abs(plain), 1)
      return {
        name: row.name,
        secure,
        plain,
        error,
        secureWidth: `${Math.max(10, (Math.abs(secure) / base) * 100)}%`,
        plainWidth: `${Math.max(10, (Math.abs(plain) / base) * 100)}%`,
      }
    })
    .slice(0, 8)
})

const correlationCards = computed(() => {
  const result = props.currentResult
  if (!result || resultKind.value !== 'correlation') {
    return []
  }
  const dsName = props.activeRecord?.dataset_name ?? ''
  return [
    { label: '特征对', value: `${fieldLabel(dsName, result.feature_x)} / ${fieldLabel(dsName, result.feature_y)}` },
    { label: '安全相关系数', value: props.formatNumber(result.secure_value) },
    { label: '明文相关系数', value: props.formatNumber(result.plain_value) },
    { label: '绝对误差', value: props.formatNumber(result.absolute_error, 10) },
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

const resultOption = computed(() => {
  if (resultKind.value === 'frequency') {
    return {
      backgroundColor: 'transparent',
      tooltip: { trigger: 'item' },
      legend: {
        bottom: 0,
        textStyle: { color: '#94a3b8' },
      },
      series: [
        {
          type: 'pie',
          radius: ['42%', '72%'],
          center: ['50%', '44%'],
          label: { color: '#64748b' },
          data: resultSummary.value.map((row) => ({
            name: row.name,
            value: row.secure_count ?? 0,
          })),
        },
      ],
    }
  }

  if (resultKind.value === 'correlation') {
    return {
      backgroundColor: 'transparent',
      tooltip: { trigger: 'axis' },
      xAxis: {
        type: 'category',
        data: ['安全相关系数', '明文相关系数', '绝对误差'],
        axisLabel: { color: '#94a3b8', interval: 0 },
      },
      yAxis: {
        type: 'value',
        min: -1,
        max: 1,
        axisLabel: { color: '#94a3b8' },
        splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
      },
      series: [
        {
          type: 'line',
          smooth: true,
          symbolSize: 10,
          data: [
            props.currentResult?.secure_value ?? 0,
            props.currentResult?.plain_value ?? 0,
            props.currentResult?.absolute_error ?? 0,
          ],
          lineStyle: { width: 4, color: '#1d4ed8' },
          itemStyle: { color: '#0f766e' },
        },
      ],
    }
  }

  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: {
      top: 0,
      textStyle: { color: '#94a3b8' },
    },
    grid: { left: 24, right: 16, top: 40, bottom: 24, containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(148, 163, 184, 0.12)' } },
    },
    yAxis: {
      type: 'category',
      data: resultSummary.value.map((row) => row.name),
      axisLabel: { color: '#64748b' },
      axisTick: { show: false },
      axisLine: { show: false },
    },
    series: [
      {
        name: '安全结果',
        type: 'bar',
        barWidth: 14,
        data: resultSummary.value.map((row) => row.secure_value ?? row.secure_count ?? 0),
        itemStyle: { color: '#1d4ed8', borderRadius: 8 },
      },
      {
        name: '明文结果',
        type: 'bar',
        barWidth: 14,
        data: resultSummary.value.map((row) => row.plain_value ?? row.plain_count ?? 0),
        itemStyle: { color: '#f59e0b', borderRadius: 8 },
      },
    ],
  }
})

const statsColumns = [
  { key: 'name', label: '字段' },
  { key: 'secure', label: '安全结果' },
  { key: 'plain', label: '明文结果' },
  { key: 'error', label: '绝对误差' },
]

const tableRows = computed(() => {
  if (resultKind.value === 'regression' || resultKind.value === 'stats') {
    return resultSummary.value.map((row) => ({
      name: row.name,
      secure: props.formatNumber(row.secure_value),
      plain: props.formatNumber(row.plain_value),
      error: props.formatNumber(row.absolute_error, 10),
    }))
  }
  if (resultKind.value === 'frequency') {
    return resultSummary.value.map((row) => ({
      name: row.name,
      secure: row.secure_count,
      plain: row.plain_count,
      error: row.absolute_error,
    }))
  }
  return []
})

const metricRows = computed(() => {
  return metricSummary.value.map((row) => ({
    name: row.name,
    secure: props.formatNumber(row.secure_value),
    plain: props.formatNumber(row.plain_value),
    error: props.formatNumber(row.absolute_error, 10),
  }))
})
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">执行结果</p>
        <h2>{{ activeRecord ? taskLabel(activeRecord.task_type) : '等待实验运行' }}</h2>
      </div>
      <span class="status-pill" v-if="activeRecord">实验编号 {{ activeRecord.experiment_id }}</span>
    </div>

    <template v-if="activeRecord">
      <div class="summary-grid">
        <article>
          <span>执行时间</span>
          <strong>{{ formatDate(activeRecord.created_at) }}</strong>
        </article>
        <article>
          <span>数据集</span>
          <strong>{{ datasetLabel(activeRecord.dataset_name) }}</strong>
        </article>
        <article>
          <span>参与方数量</span>
          <strong>{{ activeRecord.party_count }}</strong>
        </article>
        <article>
          <span>切分策略</span>
          <strong>{{ strategyLabel(activeRecord.strategy) }}</strong>
        </article>
      </div>

      <div class="chart-grid" v-if="performanceCards.length > 0">
        <section class="chart-panel">
          <h3>阶段耗时图</h3>
          <p>展示联合计算流程中各阶段的耗时分布。</p>
          <EChartCanvas :option="performanceOption" :height="300" />
        </section>

        <section class="chart-panel" v-if="resultKind !== 'none' && resultSummary.length > 0">
          <h3>结果对比图</h3>
          <p>
            {{
              resultKind === 'frequency'
                ? '按安全频数绘制分布，配合下方表格对比明文结果。'
                : resultKind === 'correlation'
                  ? '当前后端只返回聚合后的相关系数，因此使用折线强调安全值、明文值和误差。'
                  : '使用分组条形图对比安全结果与明文结果。'
            }}
          </p>
          <EChartCanvas :option="resultOption" :height="320" />
        </section>
      </div>

      <div v-if="resultKind === 'correlation'" class="single-metric">
        <article v-for="item in correlationCards" :key="item.label">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
        </article>
      </div>

      <div v-if="comparisonCards.length > 0" class="comparison-grid">
        <article v-for="item in comparisonCards" :key="item.name" class="comparison-card">
          <div class="comparison-head">
            <strong>{{ item.name }}</strong>
            <span>误差 {{ formatNumber(item.error, 10) }}</span>
          </div>
          <div class="comparison-row">
            <label>安全</label>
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

      <div class="table-block" v-if="tableRows.length > 0">
        <BaseDataTable :columns="statsColumns" :rows="tableRows" />
      </div>

      <div class="table-block" v-if="metricRows.length > 0">
        <BaseDataTable :columns="statsColumns" :rows="metricRows" />
      </div>
    </template>

    <div v-else class="empty-state">
      <strong>这里会展示最新实验结果</strong>
      <p>运行一次联合计算实验后，这里将同步展示耗时分布、图表对比以及结果明细表。</p>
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

.summary-grid,
.single-metric {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.summary-grid article,
.single-metric article,
.comparison-card {
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-accent);
}

.summary-grid span,
.single-metric span,
.comparison-head span,
.chart-panel p {
  color: var(--ink-muted);
}

.summary-grid strong,
.single-metric strong {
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
