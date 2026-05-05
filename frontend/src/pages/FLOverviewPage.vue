<script setup>
import CryptoOverview from '../components/CryptoOverview.vue'
import DatasetOverview from '../components/DatasetOverview.vue'
import HeroPanel from '../components/HeroPanel.vue'
import PartitionPreview from '../components/PartitionPreview.vue'
import { useFLStore } from '../stores/fl'

const flStore = useFLStore()
</script>

<template>
  <main class="page-shell">
    <HeroPanel
      title="联邦学习训练演示台"
      eyebrow="模块二前端工作台"
      description="基于 FedAvg 策略的联邦学习训练流程：各参与方在本地计算梯度后经 CKKS 同态加密上传，服务端对密文梯度聚合并更新全局模型，全程原始数据不离本地。"
      :stats="flStore.heroStats"
    />

    <section class="highlight-grid">
      <transition-group name="card-rise" tag="div" class="highlight-grid-inner">
        <article v-for="item in flStore.overviewHighlights" :key="item.label" class="highlight-card">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
          <p>{{ item.note }}</p>
        </article>
      </transition-group>
    </section>

    <section class="content-grid">
      <DatasetOverview
        :dataset-info="flStore.datasetInfo"
        :loading="flStore.loading.datasetInfo"
        :preview-columns="flStore.previewColumns"
      />

      <PartitionPreview
        :partition-preview="flStore.partitionPreview"
        :loading="flStore.loading.preview"
      />
    </section>

    <CryptoOverview
      :current-task-brief="flStore.flTaskBrief"
      :process-steps="flStore.processSteps"
      :running="flStore.loading.run"
      :active-pulse-index="flStore.activePulseIndex"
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
