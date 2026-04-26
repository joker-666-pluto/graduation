<script setup>
import { ChevronDown, Play, RefreshCcw } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { datasetLabel, fieldLabel, strategyLabel } from '../lib/formatters'
import LoadingSpinner from './LoadingSpinner.vue'

const props = defineProps({
  form: { type: Object, required: true },
  datasets: { type: Array, default: () => [] },
  datasetInfo: { type: Object, default: null },
  taskOptions: { type: Array, default: () => [] },
  selectedTask: { type: Object, required: true },
  availableFields: { type: Array, default: () => [] },
  numericFields: { type: Array, default: () => [] },
  numericFeatureCandidates: { type: Array, default: () => [] },
  currentTaskBrief: { type: Object, required: true },
  loading: { type: Object, required: true },
  errors: { type: Object, required: true },
  binaryReadyDatasetNames: { type: Array, default: () => [] },
  canRunExperiment: Boolean,
  runDisabledReason: String,
})

defineEmits(['preview-partition', 'run-experiment'])

const advancedOpen = ref(false)

const combinedErrors = computed(() => [
  props.errors.datasets,
  props.errors.preview,
  props.errors.run,
].filter(Boolean))

const selectedFeatureCount = computed(() => props.form.features.length)

function selectAllNumericFeatures() {
  props.form.features = [...props.numericFields]
}

function clearNumericFeatures() {
  props.form.features = []
}
</script>

<template>
  <aside class="control-panel card">
    <div class="section-head">
      <div>
        <p class="section-kicker">任务配置</p>
        <h2>模块一执行入口</h2>
      </div>
      <button class="ghost-button" type="button" @click="$emit('preview-partition')" :disabled="loading.preview">
        <LoadingSpinner v-if="loading.preview" :size="16" />
        <RefreshCcw v-else :size="16" />
        <span>{{ loading.preview ? '刷新中...' : '刷新切分预览' }}</span>
      </button>
    </div>

    <p v-for="message in combinedErrors" :key="message" class="error-banner">{{ message }}</p>

    <div class="form-grid">
      <label>
        <span>数据集</span>
        <select v-model="form.dataset_name">
          <option v-for="dataset in datasets" :key="dataset.name" :value="dataset.name">
            {{ datasetLabel(dataset.name) }}
          </option>
        </select>
      </label>

      <label>
        <span>任务类型</span>
        <select v-model="form.task_type">
          <option
            v-for="task in taskOptions"
            :key="task.value"
            :value="task.value"
            :disabled="task.value === 'logistic_regression' && datasetInfo && !binaryReadyDatasetNames.includes(datasetInfo.name)"
          >
            {{ task.label }}
          </option>
        </select>
      </label>

      <label>
        <span>参与方数量</span>
        <input v-model.number="form.party_count" type="number" min="2" max="10" />
      </label>

      <label>
        <span>随机种子</span>
        <input v-model.number="form.seed" type="number" />
      </label>

      <label>
        <span>切分策略</span>
        <select v-model="form.strategy">
          <option value="iid">{{ strategyLabel('iid') }}</option>
          <option value="non_iid">{{ strategyLabel('non_iid') }}</option>
        </select>
      </label>

      <label>
        <span>目标字段</span>
        <select v-model="form.target_field">
          <option v-for="field in availableFields" :key="field" :value="field">
            {{ fieldLabel(form.dataset_name, field) }}
          </option>
        </select>
      </label>
    </div>

    <div class="selector-block" v-if="selectedTask.type === 'stats' || selectedTask.type === 'linear' || selectedTask.type === 'logistic'">
      <div class="selector-head">
        <div>
          <h3>特征选择</h3>
          <span>至少选择 1 个数值字段，当前已选 {{ selectedFeatureCount }} 个</span>
        </div>
        <div class="chip-actions">
          <button type="button" class="tiny-button" @click="selectAllNumericFeatures">全选</button>
          <button type="button" class="tiny-button" @click="clearNumericFeatures">清空</button>
        </div>
      </div>
      <div class="chip-group">
        <label v-for="field in numericFields" :key="field" class="chip-option">
          <input v-model="form.features" type="checkbox" :value="field" />
          <span>{{ fieldLabel(form.dataset_name, field) }}</span>
        </label>
      </div>
    </div>

    <div class="form-grid two-column" v-if="selectedTask.type === 'frequency'">
      <label>
        <span>频数字段</span>
        <select v-model="form.feature">
          <option v-for="field in availableFields" :key="field" :value="field">
            {{ fieldLabel(form.dataset_name, field) }}
          </option>
        </select>
      </label>
    </div>

    <div class="form-grid two-column" v-if="selectedTask.type === 'correlation'">
      <label>
        <span>特征 X</span>
        <select v-model="form.feature_x">
          <option v-for="field in numericFeatureCandidates" :key="field" :value="field">
            {{ fieldLabel(form.dataset_name, field) }}
          </option>
        </select>
      </label>
      <label>
        <span>特征 Y</span>
        <select v-model="form.feature_y">
          <option v-for="field in numericFeatureCandidates" :key="field" :value="field">
            {{ fieldLabel(form.dataset_name, field) }}
          </option>
        </select>
      </label>
    </div>

    <div class="advanced-panel">
      <button class="advanced-toggle" type="button" @click="advancedOpen = !advancedOpen">
        <span>{{ advancedOpen ? '收起高级参数' : '展开高级参数' }}</span>
        <ChevronDown :size="16" :class="{ open: advancedOpen }" />
      </button>

      <transition name="section-fold">
        <div class="form-grid" v-if="advancedOpen">
          <label v-if="selectedTask.type === 'linear'">
            <span>Ridge Alpha</span>
            <input v-model.number="form.ridge_alpha" type="number" step="0.000001" min="0" />
          </label>

          <template v-if="selectedTask.type === 'logistic'">
            <label>
              <span>学习率</span>
              <input v-model.number="form.learning_rate" type="number" step="0.1" min="0.1" max="5" />
            </label>
            <label>
              <span>训练轮数</span>
              <input v-model.number="form.epochs" type="number" min="10" max="2000" />
            </label>
            <label>
              <span>L2 系数</span>
              <input v-model.number="form.l2_lambda" type="number" step="0.01" min="0" />
            </label>
          </template>
        </div>
      </transition>
    </div>

    <div class="task-brief">
      <p class="section-kicker">当前任务说明</p>
      <h3>{{ currentTaskBrief.title }}</h3>
      <p>{{ currentTaskBrief.intro }}</p>
      <p class="muted">加密对象：{{ currentTaskBrief.encryptedObjects }}</p>
    </div>

    <p v-if="runDisabledReason" class="inline-hint">{{ runDisabledReason }}</p>

    <button class="primary-button" type="button" @click="$emit('run-experiment')" :disabled="!canRunExperiment">
      <LoadingSpinner v-if="loading.run" :size="18" />
      <Play v-else :size="18" />
      <span>{{ loading.run ? '执行中...' : '运行联合计算实验' }}</span>
    </button>
  </aside>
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

.section-head,
.selector-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.section-head {
  align-items: flex-start;
}

.selector-head {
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

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.form-grid.two-column {
  grid-template-columns: 1fr;
}

label {
  display: grid;
  gap: 8px;
}

label span,
.selector-head span,
.inline-hint,
.muted {
  color: var(--ink-muted);
}

label span {
  font-size: 0.92rem;
  font-weight: 600;
}

select,
input {
  width: 100%;
  padding: 12px 14px;
  border: 1px solid rgba(148, 163, 184, 0.38);
  border-radius: 14px;
  color: var(--ink-strong);
  background: var(--surface-input);
  font: inherit;
}

.selector-block,
.task-brief,
.advanced-panel {
  margin-top: 20px;
  padding: 18px;
  border-radius: 20px;
  background: var(--surface-soft);
}

.chip-actions,
.chip-group {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.chip-group {
  margin-top: 14px;
}

.chip-option {
  position: relative;
}

.chip-option input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.chip-option span {
  display: inline-flex;
  align-items: center;
  min-height: 42px;
  padding: 0 14px;
  border: 1px solid rgba(191, 219, 254, 0.8);
  border-radius: 999px;
  background: white;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chip-option input:checked + span {
  color: white;
  border-color: var(--brand-blue);
  background: linear-gradient(135deg, #2563eb, #0f766e);
}

.primary-button,
.ghost-button,
.tiny-button,
.advanced-toggle {
  font: inherit;
  border: 0;
  cursor: pointer;
}

.primary-button,
.ghost-button,
.advanced-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.primary-button {
  width: 100%;
  margin-top: 18px;
  padding: 14px 18px;
  border-radius: 16px;
  color: white;
  font-weight: 700;
  background: linear-gradient(135deg, #1d4ed8, #0f766e);
}

.ghost-button,
.tiny-button,
.advanced-toggle {
  padding: 10px 14px;
  border-radius: 14px;
  color: var(--ink-strong);
  background: var(--surface-muted);
}

.tiny-button {
  padding: 8px 12px;
}

.advanced-toggle {
  width: 100%;
  justify-content: space-between;
  text-align: left;
}

.advanced-toggle :deep(svg) {
  transition: transform 0.2s ease;
}

.advanced-toggle :deep(svg.open) {
  transform: rotate(180deg);
}

.task-brief p,
.inline-hint {
  margin: 10px 0 0;
  line-height: 1.7;
}

.error-banner {
  margin: 16px 0 0;
  padding: 12px 14px;
  border-radius: 14px;
  color: #991b1b;
  background: rgba(254, 226, 226, 0.92);
}

.section-fold-enter-active,
.section-fold-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.section-fold-enter-from,
.section-fold-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

@media (max-width: 760px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
