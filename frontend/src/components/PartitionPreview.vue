<script setup>
import { strategyLabel } from '../lib/formatters'
import LoadingSkeleton from './LoadingSkeleton.vue'

defineProps({
  partitionPreview: { type: Object, default: null },
  loading: Boolean,
})
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">数据切分</p>
        <h2>参与方分区预览</h2>
      </div>
      <span class="status-pill" v-if="partitionPreview">
        {{ strategyLabel(partitionPreview.strategy) }}
      </span>
    </div>

    <LoadingSkeleton v-if="loading && !partitionPreview" />

    <div class="partition-grid" v-else-if="partitionPreview">
      <article v-for="party in partitionPreview.parties" :key="party.party_id" class="partition-card">
        <div>
          <h3>{{ party.party_id }}</h3>
          <p>{{ party.sample_count }} 条样本</p>
        </div>
        <dl>
          <div>
            <dt>标签最小值</dt>
            <dd>{{ party.label_min ?? '-' }}</dd>
          </div>
          <div>
            <dt>标签最大值</dt>
            <dd>{{ party.label_max ?? '-' }}</dd>
          </div>
        </dl>
      </article>
    </div>

    <div v-else class="empty-state">
      <strong>等待切分预览</strong>
      <p>选择数据集并调整参与方数量后，点击左侧“刷新切分预览”即可查看各参与方样本分布。</p>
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

.partition-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-top: 18px;
}

.partition-card {
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-partition);
}

.partition-card p {
  margin: 8px 0 0;
  color: var(--ink-body);
}

dl {
  display: grid;
  gap: 12px;
  margin: 16px 0 0;
}

dt {
  color: var(--ink-muted);
  font-size: 0.86rem;
}

dd {
  margin: 4px 0 0;
  color: var(--ink-strong);
  font-weight: 700;
}

.empty-state {
  margin-top: 18px;
  padding: 24px;
  border-radius: 20px;
  background: var(--surface-success);
}

.empty-state strong {
  color: var(--ink-title);
}

.empty-state p {
  margin: 10px 0 0;
  color: var(--ink-body);
  line-height: 1.7;
}
</style>
