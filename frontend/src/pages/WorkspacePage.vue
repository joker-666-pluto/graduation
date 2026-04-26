<script setup>
import ControlPanel from '../components/ControlPanel.vue'
import ResultPanel from '../components/ResultPanel.vue'
import { formatDate, formatMs, formatNumber } from '../lib/formatters'
import { useAnalysisStore } from '../stores/analysis'

const analysisStore = useAnalysisStore()
</script>

<template>
  <main class="workspace-grid">
    <ControlPanel
      :form="analysisStore.form"
      :datasets="analysisStore.datasets"
      :dataset-info="analysisStore.datasetInfo"
      :task-options="analysisStore.taskOptions"
      :selected-task="analysisStore.selectedTask"
      :available-fields="analysisStore.availableFields"
      :numeric-fields="analysisStore.numericFields"
      :numeric-feature-candidates="analysisStore.numericFeatureCandidates"
      :current-task-brief="analysisStore.currentTaskBrief"
      :loading="analysisStore.loading"
      :errors="analysisStore.errors"
      :binary-ready-dataset-names="analysisStore.binaryReadyDatasetNames"
      :can-run-experiment="analysisStore.canRunExperiment"
      :run-disabled-reason="analysisStore.runDisabledReason"
      @preview-partition="analysisStore.previewPartition"
      @run-experiment="analysisStore.runExperiment"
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
  </main>
</template>

<style scoped>
.workspace-grid {
  display: grid;
  grid-template-columns: minmax(320px, 420px) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

@media (max-width: 1120px) {
  .workspace-grid {
    grid-template-columns: 1fr;
  }
}
</style>
