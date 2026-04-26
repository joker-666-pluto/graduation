import { computed, reactive, ref, watch } from 'vue'
import { defineStore } from 'pinia'
import {
  binaryReadyDatasetNames,
  binaryReadyDatasets,
  taskBriefs,
  taskOptions,
} from '../constants/analysis'
import { formatMs, datasetLabel, strategyLabel } from '../lib/formatters'

export const useAnalysisStore = defineStore('analysis', () => {
  const initialized = ref(false)

  const form = reactive({
    dataset_name: '',
    task_type: 'stats_mean',
    party_count: 3,
    seed: 42,
    strategy: 'iid',
    features: [],
    feature: '',
    feature_x: '',
    feature_y: '',
    target_field: '',
    ridge_alpha: 0.000001,
    learning_rate: 0.3,
    epochs: 120,
    l2_lambda: 0,
  })

  const datasets = ref([])
  const datasetInfo = ref(null)
  const partitionPreview = ref(null)
  const activeRecord = ref(null)
  const records = ref([])
  const toasts = ref([])
  const errors = reactive({
    datasets: '',
    preview: '',
    run: '',
    records: '',
  })
  const loading = reactive({
    datasets: false,
    datasetInfo: false,
    preview: false,
    run: false,
    records: false,
  })

  const selectedTask = computed(() => taskOptions.find((item) => item.value === form.task_type) ?? taskOptions[0])
  const availableFields = computed(() => (datasetInfo.value?.preview_rows?.[0] ? Object.keys(datasetInfo.value.preview_rows[0]) : []))
  const numericFields = computed(() => datasetInfo.value?.numeric_fields ?? [])
  const numericFeatureCandidates = computed(() => {
    const labelField = datasetInfo.value?.label_field
    return numericFields.value.filter((field) => field !== labelField)
  })
  const currentTaskBrief = computed(() => taskBriefs[form.task_type])
  const currentResult = computed(() => activeRecord.value?.result ?? null)
  const currentPerformance = computed(() => activeRecord.value?.performance ?? currentResult.value?.performance ?? null)
  const previewColumns = computed(() => availableFields.value.slice(0, 8))
  const canRunExperiment = computed(() => {
    if (!form.dataset_name || loading.run) {
      return false
    }
    if (form.party_count < 2 || form.party_count > 10) {
      return false
    }
    if (selectedTask.value.type === 'stats' || selectedTask.value.type === 'linear' || selectedTask.value.type === 'logistic') {
      return form.features.length > 0
    }
    if (selectedTask.value.type === 'frequency') {
      return Boolean(form.feature)
    }
    if (selectedTask.value.type === 'correlation') {
      return Boolean(form.feature_x && form.feature_y && form.feature_x !== form.feature_y)
    }
    return true
  })
  const runDisabledReason = computed(() => {
    if (!form.dataset_name) {
      return '请先选择数据集。'
    }
    if (form.party_count < 2 || form.party_count > 10) {
      return '参与方数量需保持在 2 到 10 之间。'
    }
    if ((selectedTask.value.type === 'stats' || selectedTask.value.type === 'linear' || selectedTask.value.type === 'logistic') && form.features.length === 0) {
      return '当前任务至少需要选择一个数值特征。'
    }
    if (selectedTask.value.type === 'correlation' && (!form.feature_x || !form.feature_y || form.feature_x === form.feature_y)) {
      return '相关性分析需要选择两个不同的数值字段。'
    }
    return ''
  })
  const processSteps = computed(() => {
    const performance = currentPerformance.value
    const task = currentTaskBrief.value
    const rows = partitionPreview.value?.total_rows ?? datasetInfo.value?.total_rows ?? 0
    const parties = partitionPreview.value?.party_count ?? form.party_count
    return [
      {
        title: '数据切分',
        detail: `将 ${rows} 条样本按 ${strategyLabel(form.strategy)} 方式切分为 ${parties} 个参与方分片。`,
        value: `${parties} 方`,
        duration: null,
        state: partitionPreview.value ? 'done' : 'idle',
      },
      {
        title: '本地计算',
        detail: task.intro,
        value: performance ? `${formatMs(performance.local_compute_total_ms)} ms` : '待执行',
        duration: performance?.local_compute_total_ms ?? null,
        state: resolveStepState(1, performance),
      },
      {
        title: 'CKKS 加密',
        detail: `后端使用 TenSEAL CKKS 对“${task.encryptedObjects}”进行加密后再上报。`,
        value: performance ? `${formatMs(performance.encryption_total_ms)} ms` : '待执行',
        duration: performance?.encryption_total_ms ?? null,
        state: resolveStepState(2, performance),
      },
      {
        title: '密文聚合',
        detail: '服务端只对密文执行加法聚合，不直接接触原始样本与局部中间量明文。',
        value: performance ? `${formatMs(performance.aggregation_total_ms)} ms` : '待执行',
        duration: performance?.aggregation_total_ms ?? null,
        state: resolveStepState(3, performance),
      },
      {
        title: '统一解密',
        detail: '聚合完成后统一解密得到全局结果，并与集中式明文计算做一致性对照。',
        value: performance ? `${formatMs(performance.decryption_total_ms)} ms` : '待执行',
        duration: performance?.decryption_total_ms ?? null,
        state: resolveStepState(4, performance),
      },
    ]
  })
  const heroStats = computed(() => [
    {
      label: '可选数据集',
      value: String(datasets.value.length),
      accent: 'blue',
      hint: '自动从模块一后端读取',
    },
    {
      label: '实验记录',
      value: String(records.value.length),
      accent: 'green',
      hint: '支持回看历史快照',
    },
    {
      label: '当前参与方',
      value: String(form.party_count),
      accent: 'amber',
      hint: strategyLabel(form.strategy),
    },
  ])
  const overviewHighlights = computed(() => [
    {
      label: '当前任务',
      value: currentTaskBrief.value.title,
      note: currentTaskBrief.value.encryptedObjects,
    },
    {
      label: '最近实验',
      value: activeRecord.value ? taskLabel(activeRecord.value.task_type) : '尚未运行',
      note: activeRecord.value ? `编号 ${activeRecord.value.experiment_id}` : '运行一次实验后自动更新',
    },
    {
      label: '活跃数据集',
      value: datasetInfo.value ? datasetLabel(datasetInfo.value.name) : '等待选择',
      note: datasetInfo.value?.scenario ?? '将在左侧配置后同步展示',
    },
  ])

  watch(
    () => form.dataset_name,
    async (datasetName) => {
      if (!initialized.value) {
        return
      }
      if (!datasetName) {
        datasetInfo.value = null
        partitionPreview.value = null
        return
      }
      await loadDatasetInfo(datasetName)
    },
  )

  watch(
    () => datasetInfo.value,
    (info) => {
      if (!initialized.value || !info) {
        return
      }
      syncFormWithDataset(info)
      previewPartition()
    },
  )

  function resolveStepState(index, performance) {
    if (performance) {
      return 'done'
    }
    if (loading.run) {
      return activePulseIndex.value === index ? 'active' : 'pending'
    }
    return 'idle'
  }

  const activePulseIndex = ref(1)
  let pulseTimer = null

  watch(
    () => loading.run,
    (running) => {
      if (running) {
        activePulseIndex.value = 1
        pulseTimer = window.setInterval(() => {
          activePulseIndex.value = activePulseIndex.value >= 4 ? 1 : activePulseIndex.value + 1
        }, 900)
      } else if (pulseTimer) {
        window.clearInterval(pulseTimer)
        pulseTimer = null
      }
    },
  )

  async function init() {
    if (initialized.value) {
      return
    }
    initialized.value = true
    await Promise.all([loadDatasets(), loadRecords()])
  }

  async function apiRequest(path, options = {}) {
    const response = await fetch(path, {
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers ?? {}),
      },
      ...options,
    })
    if (!response.ok) {
      const payload = await response.json().catch(() => ({}))
      throw new Error(payload.detail || '请求失败，请确认后端服务已启动。')
    }
    return response.json()
  }

  async function loadDatasets() {
    loading.datasets = true
    errors.datasets = ''
    try {
      const payload = await apiRequest('/module1/datasets')
      datasets.value = payload.datasets ?? []
      if (!form.dataset_name && datasets.value.length > 0) {
        form.dataset_name = datasets.value[0].name
      }
    } catch (error) {
      reportError('datasets', error)
    } finally {
      loading.datasets = false
    }
  }

  async function loadDatasetInfo(datasetName) {
    loading.datasetInfo = true
    errors.datasets = ''
    try {
      datasetInfo.value = await apiRequest(`/module1/datasets/${datasetName}`)
    } catch (error) {
      reportError('datasets', error)
    } finally {
      loading.datasetInfo = false
    }
  }

  async function previewPartition() {
    if (!form.dataset_name) {
      return
    }
    loading.preview = true
    errors.preview = ''
    try {
      partitionPreview.value = await apiRequest('/module1/datasets/partition', {
        method: 'POST',
        body: JSON.stringify({
          dataset_name: form.dataset_name,
          party_count: form.party_count,
          seed: form.seed,
          strategy: form.strategy,
        }),
      })
    } catch (error) {
      reportError('preview', error)
    } finally {
      loading.preview = false
    }
  }

  async function runExperiment() {
    if (!canRunExperiment.value) {
      pushToast('warning', '参数还不完整', runDisabledReason.value || '请检查任务配置后再执行。')
      return
    }

    loading.run = true
    errors.run = ''
    try {
      const payload = buildExperimentPayload()
      activeRecord.value = await apiRequest('/module1/analysis/experiments/run', {
        method: 'POST',
        body: JSON.stringify(payload),
      })
      partitionPreview.value = activeRecord.value.partition_preview
      await loadRecords()
      pushToast('success', '实验运行成功', `已生成实验快照 ${activeRecord.value.experiment_id}。`)
    } catch (error) {
      reportError('run', error)
    } finally {
      loading.run = false
    }
  }

  async function loadRecords() {
    loading.records = true
    errors.records = ''
    try {
      const payload = await apiRequest('/module1/analysis/experiments/records')
      records.value = payload.records ?? []
    } catch (error) {
      reportError('records', error)
    } finally {
      loading.records = false
    }
  }

  async function loadRecordDetail(experimentId) {
    loading.records = true
    errors.records = ''
    try {
      activeRecord.value = await apiRequest(`/module1/analysis/experiments/records/${experimentId}`)
      partitionPreview.value = activeRecord.value.partition_preview
      if (activeRecord.value.dataset_name !== form.dataset_name) {
        form.dataset_name = activeRecord.value.dataset_name
      }
      form.task_type = activeRecord.value.task_type
      form.party_count = activeRecord.value.party_count
      form.strategy = activeRecord.value.strategy
      pushToast('info', '已切换实验快照', `正在查看 ${activeRecord.value.experiment_id} 的执行结果。`)
    } catch (error) {
      reportError('records', error)
    } finally {
      loading.records = false
    }
  }

  function syncFormWithDataset(info) {
    const labelField = info.label_field
    const fields = info.preview_rows?.[0] ? Object.keys(info.preview_rows[0]) : []
    const numerics = info.numeric_fields ?? []
    const numericPool = numerics.filter((field) => field !== labelField)

    if (form.task_type === 'logistic_regression' && !binaryReadyDatasets.has(info.name)) {
      form.task_type = info.name === 'diabetes' ? 'linear_regression' : 'stats_mean'
    }
    if (!form.target_field || !fields.includes(form.target_field)) {
      form.target_field = labelField
    }
    if (!form.feature || !fields.includes(form.feature)) {
      form.feature = labelField || fields[0] || ''
    }
    if (!form.feature_x || !numericPool.includes(form.feature_x)) {
      form.feature_x = numericPool[0] || numerics[0] || ''
    }
    if (!form.feature_y || !numericPool.includes(form.feature_y) || form.feature_y === form.feature_x) {
      form.feature_y = numericPool.find((field) => field !== form.feature_x) || numericPool[0] || numerics[1] || ''
    }
    if (form.features.length === 0 || form.features.some((field) => !numerics.includes(field))) {
      form.features = numericPool.slice(0, info.name === 'adult_income' ? 4 : 3)
    }
  }

  function buildExperimentPayload() {
    const payload = {
      task_type: form.task_type,
      dataset_name: form.dataset_name,
      party_count: form.party_count,
      seed: form.seed,
      strategy: form.strategy,
      target_field: form.target_field || null,
      ridge_alpha: Number(form.ridge_alpha),
      learning_rate: Number(form.learning_rate),
      epochs: Number(form.epochs),
      l2_lambda: Number(form.l2_lambda),
    }

    if (form.task_type === 'stats_mean' || form.task_type === 'stats_variance' || form.task_type === 'linear_regression' || form.task_type === 'logistic_regression') {
      payload.features = form.features
    }
    if (form.task_type === 'stats_frequency') {
      payload.feature = form.feature
    }
    if (form.task_type === 'correlation_pearson') {
      payload.feature_x = form.feature_x
      payload.feature_y = form.feature_y
    }
    return payload
  }

  function taskLabel(value) {
    return taskOptions.find((item) => item.value === value)?.label ?? value
  }

  function reportError(scope, error) {
    const message = error instanceof Error ? error.message : '发生未知错误。'
    errors[scope] = message
    pushToast('error', '操作失败', message)
  }

  function pushToast(type, title, message) {
    const id = `${Date.now()}-${Math.random().toString(16).slice(2)}`
    toasts.value = [...toasts.value, { id, type, title, message }]
    window.setTimeout(() => removeToast(id), 3600)
  }

  function removeToast(id) {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
  }

  return {
    activePulseIndex,
    activeRecord,
    availableFields,
    binaryReadyDatasetNames,
    canRunExperiment,
    currentPerformance,
    currentResult,
    currentTaskBrief,
    datasetInfo,
    datasets,
    errors,
    form,
    heroStats,
    init,
    loadRecordDetail,
    loadRecords,
    loading,
    numericFeatureCandidates,
    numericFields,
    overviewHighlights,
    partitionPreview,
    previewColumns,
    previewPartition,
    processSteps,
    records,
    removeToast,
    runDisabledReason,
    runExperiment,
    selectedTask,
    taskLabel,
    taskOptions,
    toasts,
  }
})
