<script setup>
import { Eye, X } from 'lucide-vue-next'
import { datasetLabel } from '../lib/formatters'

defineProps({
  open: Boolean,
  record: {
    type: Object,
    default: null,
  },
  taskLabel: {
    type: Function,
    required: true,
  },
  formatDate: {
    type: Function,
    required: true,
  },
})

defineEmits(['close'])
</script>

<template>
  <transition name="drawer-slide">
    <div v-if="open" class="drawer-overlay" @click.self="$emit('close')">
      <aside class="drawer-panel">
        <div class="drawer-head">
          <div>
            <p class="drawer-kicker">实验速览</p>
            <h3>{{ record ? taskLabel(record.task_type) : '未选择记录' }}</h3>
          </div>
          <button type="button" class="drawer-close" @click="$emit('close')">
            <X :size="16" />
          </button>
        </div>

        <template v-if="record">
          <div class="drawer-grid">
            <article>
              <span>实验编号</span>
              <strong>{{ record.experiment_id }}</strong>
            </article>
            <article>
              <span>数据集</span>
              <strong>{{ datasetLabel(record.dataset_name) }}</strong>
            </article>
            <article>
              <span>时间</span>
              <strong>{{ formatDate(record.created_at) }}</strong>
            </article>
            <article>
              <span>参与方</span>
              <strong>{{ record.party_count }} 方</strong>
            </article>
          </div>

          <div class="drawer-note">
            <strong><Eye :size="16" /> 查看说明</strong>
            <p>右侧主面板已经同步切换到这条实验快照。你可以继续筛选列表，或在这里快速确认数据集、策略和执行时间。</p>
          </div>
        </template>
      </aside>
    </div>
  </transition>
</template>

<style scoped>
.drawer-overlay {
  position: fixed;
  inset: 0;
  z-index: 35;
  display: flex;
  justify-content: flex-end;
  background: rgba(15, 23, 42, 0.22);
  backdrop-filter: blur(4px);
}

.drawer-panel {
  width: min(420px, 100%);
  height: 100%;
  padding: 24px;
  background: var(--surface-card-strong);
  box-shadow: -18px 0 60px rgba(15, 23, 42, 0.16);
}

.drawer-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.drawer-kicker {
  margin: 0 0 8px;
  color: var(--brand-amber);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

h3 {
  margin: 0;
  color: var(--ink-title);
}

.drawer-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 0;
  padding: 10px;
  border-radius: 14px;
  color: var(--ink-strong);
  background: var(--surface-muted);
  font: inherit;
  cursor: pointer;
}

.drawer-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 22px;
}

.drawer-grid article,
.drawer-note {
  padding: 16px;
  border-radius: 18px;
  background: var(--surface-soft);
}

.drawer-grid span,
.drawer-note p {
  color: var(--ink-muted);
}

.drawer-grid strong,
.drawer-note strong {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 8px;
  color: var(--ink-strong);
}

.drawer-note {
  margin-top: 16px;
}

.drawer-note p {
  margin: 10px 0 0;
  line-height: 1.7;
}

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition: opacity 0.2s ease;
}

.drawer-slide-enter-from,
.drawer-slide-leave-to {
  opacity: 0;
}

.drawer-panel {
  transition: transform 0.22s ease;
}

.drawer-slide-enter-from .drawer-panel,
.drawer-slide-leave-to .drawer-panel {
  transform: translateX(32px);
}

@media (max-width: 760px) {
  .drawer-grid {
    grid-template-columns: 1fr;
  }
}
</style>
