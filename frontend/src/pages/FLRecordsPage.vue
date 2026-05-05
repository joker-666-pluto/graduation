<script setup>
import { ref } from 'vue'
import ExperimentRecords from '../components/ExperimentRecords.vue'
import FLResultPanel from '../components/FLResultPanel.vue'
import { formatDate, formatMs, formatNumber, datasetLabel, strategyLabel } from '../lib/formatters'
import { useFLStore } from '../stores/fl'

const flStore = useFLStore()
const drawerOpen = ref(false)

function strategyDisplayName(strategy) {
  return strategyLabel(strategy)
}

function recordTitle(record) {
  return `FedAvg · ${datasetLabel(record.dataset_name)}`
}

async function handleSelectRecord(experimentId) {
  await flStore.loadRecordDetail(experimentId)
}

async function handlePeekRecord(experimentId) {
  await flStore.loadRecordDetail(experimentId)
  drawerOpen.value = true
}

function closeDrawer() {
  drawerOpen.value = false
}
</script>

<template>
  <main class="records-grid">
    <section class="card">
      <div class="section-head">
        <div>
          <p class="section-kicker">实验记录</p>
          <h2>联邦学习实验快照</h2>
        </div>
      </div>

      <div class="records-list" v-if="flStore.records.length > 0">
        <article
          v-for="record in flStore.records"
          :key="record.experiment_id"
          class="record-item"
          :class="{ active: flStore.activeRecord?.experiment_id === record.experiment_id }"
          @click="handleSelectRecord(record.experiment_id)"
        >
          <div class="record-main">
            <strong>{{ recordTitle(record) }}</strong>
            <span>{{ record.party_count }} 方 · {{ strategyDisplayName(record.strategy) }} · {{ record.rounds }} 轮</span>
            <time>{{ formatDate(record.created_at) }}</time>
          </div>
        </article>
      </div>

      <p v-else class="muted">暂无联邦学习实验记录，运行一次训练并保存后会在这里保留结果快照。</p>
    </section>

    <FLResultPanel
      :active-record="flStore.activeRecord"
      :current-result="flStore.currentResult"
      :current-performance="flStore.currentPerformance"
      :format-date="formatDate"
      :format-ms="formatMs"
      :format-number="formatNumber"
    />
  </main>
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

h2 {
  margin: 0;
  color: var(--ink-title);
}

.records-grid {
  display: grid;
  grid-template-columns: minmax(320px, 430px) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

.records-list {
  display: grid;
  gap: 12px;
  margin-top: 18px;
}

.record-item {
  padding: 14px;
  border-radius: 18px;
  color: var(--ink-strong);
  background: var(--surface-soft);
  cursor: pointer;
  transition: transform 0.15s ease;
}

.record-item:hover {
  transform: translateY(-1px);
}

.record-item.active {
  color: white;
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.record-main {
  display: grid;
  gap: 6px;
  padding: 2px 4px;
}

.record-item span,
.record-item time,
.muted {
  color: var(--ink-muted);
}

.record-item.active span,
.record-item.active time {
  color: rgba(255, 255, 255, 0.86);
}

@media (max-width: 1120px) {
  .records-grid {
    grid-template-columns: 1fr;
  }
}
</style>
