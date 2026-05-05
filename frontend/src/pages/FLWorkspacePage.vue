<script setup>
import FLConfigPanel from '../components/FLConfigPanel.vue'
import FLResultPanel from '../components/FLResultPanel.vue'
import PartitionPreview from '../components/PartitionPreview.vue'
import { formatDate, formatMs, formatNumber } from '../lib/formatters'
import { useFLStore } from '../stores/fl'

const flStore = useFLStore()
</script>

<template>
  <main class="workspace-grid">
    <FLConfigPanel
      :form="flStore.form"
      :datasets="flStore.datasets"
      :dataset-info="flStore.datasetInfo"
      :numeric-fields="flStore.numericFields"
      :numeric-feature-candidates="flStore.numericFeatureCandidates"
      :loading="flStore.loading"
      :errors="flStore.errors"
      :can-run-training="flStore.canRunTraining"
      :run-disabled-reason="flStore.runDisabledReason"
      @preview-partition="flStore.previewPartition"
      @run-training="flStore.runTraining"
      @run-experiment="flStore.runExperiment"
    />

    <div class="right-column">
      <PartitionPreview
        :partition-preview="flStore.partitionPreview"
        :loading="flStore.loading.preview"
      />

      <FLResultPanel
        :active-record="flStore.activeRecord"
        :current-result="flStore.currentResult"
        :current-performance="flStore.currentPerformance"
        :format-date="formatDate"
        :format-ms="formatMs"
        :format-number="formatNumber"
      />
    </div>
  </main>
</template>

<style scoped>
.workspace-grid {
  display: grid;
  grid-template-columns: minmax(320px, 420px) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

.right-column {
  display: grid;
  gap: 24px;
}

@media (max-width: 1120px) {
  .workspace-grid {
    grid-template-columns: 1fr;
  }
}
</style>
