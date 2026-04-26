<script setup>
import CryptoOverview from '../components/CryptoOverview.vue'
import DatasetOverview from '../components/DatasetOverview.vue'
import HeroPanel from '../components/HeroPanel.vue'
import PartitionPreview from '../components/PartitionPreview.vue'
import { useAnalysisStore } from '../stores/analysis'

const analysisStore = useAnalysisStore()
</script>

<template>
  <main class="page-shell">
    <HeroPanel
      title="隐私保护联合计算演示台"
      eyebrow="模块一前端工作台"
      description="把数据集总览、参与方切分、CKKS 链路和当前实验上下文拆成更清晰的页面结构，便于演示与继续扩展。"
      :stats="analysisStore.heroStats"
    />

    <section class="highlight-grid">
      <transition-group name="card-rise" tag="div" class="highlight-grid-inner">
        <article v-for="item in analysisStore.overviewHighlights" :key="item.label" class="highlight-card">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
          <p>{{ item.note }}</p>
        </article>
      </transition-group>
    </section>

    <section class="content-grid">
      <DatasetOverview
        :dataset-info="analysisStore.datasetInfo"
        :loading="analysisStore.loading.datasetInfo"
        :preview-columns="analysisStore.previewColumns"
      />

      <PartitionPreview
        :partition-preview="analysisStore.partitionPreview"
        :loading="analysisStore.loading.preview"
      />
    </section>

    <CryptoOverview
      :current-task-brief="analysisStore.currentTaskBrief"
      :process-steps="analysisStore.processSteps"
      :running="analysisStore.loading.run"
      :active-pulse-index="analysisStore.activePulseIndex"
    />
  </main>
</template>

<style scoped>
.page-shell {
  display: grid;
  gap: 24px;
}

.highlight-grid-inner {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.highlight-card {
  padding: 20px;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 24px;
  background: var(--surface-card);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(18px);
}

.highlight-card span,
.highlight-card p {
  color: var(--ink-muted);
}

.highlight-card strong {
  display: block;
  margin: 10px 0 8px;
  color: var(--ink-title);
  font-size: 1.2rem;
}

.highlight-card p {
  margin: 0;
  line-height: 1.6;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
  align-items: start;
}

.card-rise-enter-active,
.card-rise-leave-active {
  transition: opacity 0.24s ease, transform 0.24s ease;
}

.card-rise-enter-from,
.card-rise-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

@media (max-width: 1120px) {
  .highlight-grid-inner,
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
