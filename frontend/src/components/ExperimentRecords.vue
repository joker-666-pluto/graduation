<script setup>
import { Eye, RefreshCcw, Search } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { datasetLabel, strategyLabel } from '../lib/formatters'
import LoadingSpinner from './LoadingSpinner.vue'

const props = defineProps({
  records: { type: Array, default: () => [] },
  loading: Boolean,
  errorMessage: String,
  activeExperimentId: String,
  taskLabel: { type: Function, required: true },
  formatDate: { type: Function, required: true },
})

defineEmits(['refresh-records', 'select-record', 'peek-record'])

const search = ref('')
const filterTask = ref('all')

const taskFilters = computed(() => {
  const values = Array.from(new Set(props.records.map((item) => item.task_type)))
  return values.map((value) => ({ value, label: props.taskLabel(value) }))
})

const filteredRecords = computed(() => {
  return props.records.filter((record) => {
    const byTask = filterTask.value === 'all' || record.task_type === filterTask.value
    const keyword = search.value.trim().toLowerCase()
    const haystack = `${props.taskLabel(record.task_type)} ${record.dataset_name} ${record.strategy}`.toLowerCase()
    const byKeyword = keyword ? haystack.includes(keyword) : true
    return byTask && byKeyword
  })
})
</script>

<template>
  <section class="card">
    <div class="section-head">
      <div>
        <p class="section-kicker">实验记录</p>
        <h2>历史执行快照</h2>
      </div>
      <button class="ghost-button" type="button" @click="$emit('refresh-records')" :disabled="loading">
        <LoadingSpinner v-if="loading" :size="16" />
        <RefreshCcw v-else :size="16" />
        <span>{{ loading ? '刷新中...' : '刷新列表' }}</span>
      </button>
    </div>

    <div class="toolbar" v-if="records.length > 0">
      <label class="search-field">
        <Search :size="16" />
        <input v-model="search" type="search" placeholder="搜索任务、数据集或策略" />
      </label>
      <select v-model="filterTask">
        <option value="all">全部任务</option>
        <option v-for="task in taskFilters" :key="task.value" :value="task.value">{{ task.label }}</option>
      </select>
    </div>

    <p v-if="errorMessage" class="error-banner">{{ errorMessage }}</p>

    <div class="records-list" v-if="filteredRecords.length > 0">
      <article
        v-for="record in filteredRecords"
        :key="record.experiment_id"
        class="record-item"
        :class="{ active: activeExperimentId === record.experiment_id }"
      >
        <button
          type="button"
          class="record-main"
          @click="$emit('select-record', record.experiment_id)"
        >
          <strong>{{ taskLabel(record.task_type) }}</strong>
          <span>{{ datasetLabel(record.dataset_name) }} · {{ record.party_count }} 方 · {{ strategyLabel(record.strategy) }}</span>
          <time>{{ formatDate(record.created_at) }}</time>
        </button>
        <button type="button" class="peek-button" @click="$emit('peek-record', record.experiment_id)">
          <span>查看速览</span>
          <Eye :size="16" />
        </button>
      </article>
    </div>

    <p v-else class="muted">
      {{ records.length > 0 ? '没有符合当前筛选条件的实验记录。' : '暂无实验记录，运行一次联合计算后会在这里保留结果快照。' }}
    </p>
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

.ghost-button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  border: 0;
  padding: 10px 14px;
  border-radius: 14px;
  color: var(--ink-strong);
  background: var(--surface-muted);
  font: inherit;
  cursor: pointer;
}

.toolbar {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 180px;
  gap: 12px;
  margin-top: 18px;
}

.toolbar select,
.search-field {
  width: 100%;
}

.search-field {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 12px;
  border: 1px solid rgba(148, 163, 184, 0.38);
  border-radius: 14px;
  color: var(--ink-muted);
  background: var(--surface-input);
}

.toolbar input,
.toolbar select {
  padding: 12px 14px;
  border: 0;
  color: var(--ink-strong);
  background: transparent;
  font: inherit;
}

.records-list {
  display: grid;
  gap: 12px;
  margin-top: 18px;
}

.record-item {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  padding: 14px;
  border-radius: 18px;
  color: var(--ink-strong);
  background: var(--surface-soft);
}

.record-item.active {
  color: white;
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.record-main,
.peek-button {
  border: 0;
  font: inherit;
  cursor: pointer;
}

.record-main {
  display: grid;
  gap: 6px;
  padding: 2px 4px;
  text-align: left;
  color: inherit;
  background: transparent;
}

.peek-button {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  align-self: center;
  padding: 10px 12px;
  border-radius: 12px;
  color: var(--ink-title);
  background: var(--surface-muted);
}

.record-item.active span,
.record-item.active time,
.record-item.active .peek-button {
  color: rgba(255, 255, 255, 0.86);
}

.record-item.active .peek-button {
  background: rgba(255, 255, 255, 0.14);
}

.record-item span,
.record-item time,
.muted {
  color: var(--ink-muted);
}

.error-banner {
  margin: 16px 0 0;
  padding: 12px 14px;
  border-radius: 14px;
  color: #991b1b;
  background: rgba(254, 226, 226, 0.92);
}

@media (max-width: 760px) {
  .toolbar {
    grid-template-columns: 1fr;
  }

  .record-item {
    grid-template-columns: 1fr;
  }
}
</style>
