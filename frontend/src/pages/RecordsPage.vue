<script setup>
import { ref } from 'vue'
import ExperimentRecords from '../components/ExperimentRecords.vue'
import RecordDetailDrawer from '../components/RecordDetailDrawer.vue'
import ResultPanel from '../components/ResultPanel.vue'
import { formatDate, formatMs, formatNumber } from '../lib/formatters'
import { useAnalysisStore } from '../stores/analysis'

const analysisStore = useAnalysisStore()
const drawerOpen = ref(false)

async function handleSelectRecord(experimentId) {
  await analysisStore.loadRecordDetail(experimentId)
}

async function handlePeekRecord(experimentId) {
  await analysisStore.loadRecordDetail(experimentId)
  drawerOpen.value = true
}

function closeDrawer() {
  drawerOpen.value = false
}
</script>

<template>
  <main class="records-grid">
    <ExperimentRecords
      :records="analysisStore.records"
      :loading="analysisStore.loading.records"
      :error-message="analysisStore.errors.records"
      :active-experiment-id="analysisStore.activeRecord?.experiment_id ?? ''"
      :task-label="analysisStore.taskLabel"
      :format-date="formatDate"
      @refresh-records="analysisStore.loadRecords"
      @select-record="handleSelectRecord"
      @peek-record="handlePeekRecord"
    />

    <ResultPanel
      :active-record="analysisStore.activeRecord"
      :current-result="analysisStore.currentResult"
      :current-performance="analysisStore.currentPerformance"
      :format-date="formatDate"
      :format-ms="formatMs"
      :format-number="formatNumber"
      :task-label="analysisStore.taskLabel"
    />

    <RecordDetailDrawer
      :open="drawerOpen"
      :record="analysisStore.activeRecord"
      :task-label="analysisStore.taskLabel"
      :format-date="formatDate"
      @close="closeDrawer"
    />
  </main>
</template>

<style scoped>
.records-grid {
  display: grid;
  grid-template-columns: minmax(320px, 430px) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

@media (max-width: 1120px) {
  .records-grid {
    grid-template-columns: 1fr;
  }
}
</style>
