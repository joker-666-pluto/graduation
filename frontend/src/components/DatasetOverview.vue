<script setup>
import { datasetLabel, fieldLabel } from '../lib/formatters'
import BaseDataTable from './BaseDataTable.vue'
import LoadingSkeleton from './LoadingSkeleton.vue'

defineProps({
  datasetInfo: { type: Object, default: null },
  loading: Boolean,
  previewColumns: { type: Array, default: () => [] },
})
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">数据集概览</p>
        <h2>{{ datasetInfo ? datasetLabel(datasetInfo.name) : '等待加载数据集' }}</h2>
      </div>
      <span class="status-pill" v-if="loading">加载中</span>
    </div>

    <LoadingSkeleton v-if="loading && !datasetInfo" />

    <template v-else-if="datasetInfo">
      <div class="summary-grid">
        <article>
          <span>应用场景</span>
          <strong>{{ datasetInfo.scenario }}</strong>
        </article>
        <article>
          <span>标签字段</span>
          <strong>{{ fieldLabel(datasetInfo.name, datasetInfo.label_field) }}</strong>
        </article>
        <article>
          <span>样本量</span>
          <strong>{{ datasetInfo.total_rows }}</strong>
        </article>
        <article>
          <span>数值字段</span>
          <strong>{{ datasetInfo.numeric_fields.length }}</strong>
        </article>
      </div>

      <p class="dataset-description">{{ datasetInfo.description }}</p>

      <div class="pill-row">
        <span class="pill" v-for="task in datasetInfo.supported_tasks" :key="task">{{ task }}</span>
      </div>

      <div class="table-holder">
        <BaseDataTable
          :columns="previewColumns.map((column) => ({ key: column, label: fieldLabel(datasetInfo.name, column) }))"
          :rows="datasetInfo.preview_rows"
        />
      </div>
    </template>

    <div v-else class="empty-state">
      <strong>等待数据集接入</strong>
      <p>左侧选择一个数据集后，这里会展示字段概览、样本信息和前几行预览。</p>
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

h2 {
  margin: 0;
  color: var(--ink-title);
}

.status-pill,
.pill {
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

.summary-grid article {
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-accent);
}

.summary-grid span {
  color: var(--ink-muted);
}

.summary-grid strong {
  display: block;
  margin-top: 10px;
  color: var(--ink-strong);
  font-size: 1.1rem;
}

.dataset-description,
.empty-state p {
  color: var(--ink-body);
  line-height: 1.7;
}

.pill-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 16px;
}

.table-holder {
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
</style>
