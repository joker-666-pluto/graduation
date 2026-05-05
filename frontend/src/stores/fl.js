import { computed, reactive, ref, watch } from 'vue'
import { defineStore } from 'pinia'
import { flTaskBrief } from '../constants/fl'
import { datasetLabel, strategyLabel, formatMs } from '../lib/formatters'

export const useFLStore = defineStore('fl', () => {
  const initialized = ref(false)

  const form = reactive({
    dataset_name: '',
    features: [],
    target_field: '',
    party_count: 3,
    seed: 42,
    strategy: 'iid',
    learning_rate: 0.01,
    rounds: 10,
    local_epochs: 1,
    l2_lambda: 0.0,
    test_ratio: 0.2,
  })

  const datasets = ref([])
  const datasetInfo = ref(null)
  const partitionPreview = ref(null)
  const trainingResult = ref(null)
  const records = ref([])
  const activeRecord = ref(null)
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

  const numericFields = computed(() => datasetInfo.value?.numeric_fields ?? [])
  const labelField = computed(() => datasetInfo.value?.label_field ?? '')
  const availableFields = computed(() =>
    datasetInfo.value?.preview_rows?.[0] ? Object.keys(datasetInfo.value.preview_rows[0]) : [],
  )
  const previewColumns = computed(() => availableFields.value.slice(0, 8))
  const numericFeatureCandidates = computed(() =>
    numericFields.value.filter((field) => field !== form.target_field && field !== labelField.value),
  )
  const canRunTraining = computed(() => {
    if (!form.dataset_name || loading.run) return false
    if (form.party_count < 2 || form.party_count > 10) return false
    return form.features.length > 0
  })
  const runDisabledReason = computed(() => {
    if (!form.dataset_name) return '请先选择数据集。'
    if (form.party_count < 2 || form.party_count > 10) return '参与方数量需保持在 2 到 10 之间。'
    if (form.features.length === 0) return '至少需要选择一个数值特征。'
    return ''
  })
  const currentResult = computed(() => {
    if (activeRecord.value?.result) return activeRecord.value.result
    return trainingResult.value ?? null
  })
  const currentPerformance = computed(() => {
    if (activeRecord.value?.performance) return activeRecord.value.performance
    return currentResult.value?.performance ?? null
  })
  const processSteps = computed(() => {
    const performance = currentPerformance.value
    const rows = partitionPreview.value?.total_rows ?? datasetInfo.value?.total_rows ?? 0
    const parties = partitionPreview.value?.party_count ?? form.party_count
    return [
      {
        title: '数据切分',
        detail: `将 ${rows} 条样本按 ${strategyLabel(form.strategy)} 方式切分为 ${parties} 个参与方分片，再按 ${Math.round((1 - form.test_ratio) * 100)}/${Math.round(form.test_ratio * 100)} 拆分训练/测试集。`,
        value: `${parties} 方`,
        duration: null,
        state: partitionPreview.value ? 'done' : 'idle',
      },
      {
        title: '本地梯度计算',
        detail: flTaskBrief.intro,
        value: performance ? `${formatMs(performance.local_compute_total_ms)} ms` : '待执行',
        duration: performance?.local_compute_total_ms ?? null,
        state: resolveStepState(1, performance),
      },
      {
        title: 'CKKS 加密梯度',
        detail: `各参与方使用 TenSEAL CKKS 对梯度向量和样本数加密后上传，服务端仅接触密文。`,
        value: performance ? `${formatMs(performance.encryption_total_ms)} ms` : '待执行',
        duration: performance?.encryption_total_ms ?? null,
        state: resolveStepState(2, performance),
      },
      {
        title: '密文 FedAvg 聚合',
        detail: '服务端对密文梯度执行加法聚合，同时聚合密文样本数，等价于按样本数加权的梯度平均。',
        value: performance ? `${formatMs(performance.aggregation_total_ms)} ms` : '待执行',
        duration: performance?.aggregation_total_ms ?? null,
        state: resolveStepState(3, performance),
      },
      {
        title: '解密与模型更新',
        detail: '聚合后统一解密得到全局平均梯度，应用 L2 正则化后使用学习率更新全局模型权重。',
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
      hint: '联邦学习支持的数据集',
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
      label: '训练算法',
      value: flTaskBrief.title,
      note: flTaskBrief.encryptedObjects,
    },
    {
      label: '最近实验',
      value: activeRecord.value ? `FedAvg · ${datasetLabel(activeRecord.value.dataset_name)}` : '尚未运行',
      note: activeRecord.value ? `编号 ${activeRecord.value.experiment_id}` : '运行一次训练后自动更新',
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
      if (!initialized.value) return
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
      if (!initialized.value || !info) return
      syncFormWithDataset(info)
      previewPartition()
    },
  )

  watch(
    () => [form.party_count, form.seed, form.strategy],
    () => {
      if (!initialized.value || !form.dataset_name) return
      previewPartition()
    },
  )

  function resolveStepState(index, performance) {
    if (performance) return 'done'
    if (loading.run) return activePulseIndex.value === index ? 'active' : 'pending'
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
    if (initialized.value) return
    initialized.value = true
    await Promise.all([loadDatasets(), loadRecords()])
  }

  async function apiRequest(path, options = {}) {
    const response = await fetch(path, {
      headers: { 'Content-Type': 'application/json', ...(options.headers ?? {}) },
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
        const flDs = datasets.value.find((d) => d.name === 'california_housing')
        form.dataset_name = flDs ? flDs.name : datasets.value[0].name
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
    if (!form.dataset_name) return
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

  async function runTraining() {
    if (!canRunTraining.value) {
      pushToast('warning', '参数还不完整', runDisabledReason.value || '请检查配置后再执行。')
      return
    }
    loading.run = true
    errors.run = ''
    try {
      trainingResult.value = await apiRequest('/module2/federated/train', {
        method: 'POST',
        body: JSON.stringify({
          dataset_name: form.dataset_name,
          features: form.features,
          target_field: form.target_field || null,
          party_count: form.party_count,
          seed: form.seed,
          strategy: form.strategy,
          learning_rate: form.learning_rate,
          rounds: form.rounds,
          local_epochs: form.local_epochs,
          l2_lambda: form.l2_lambda,
          test_ratio: form.test_ratio,
        }),
      })
      partitionPreview.value = trainingResult.value.partition_preview
      activeRecord.value = null
      pushToast('success', '联邦训练完成', `已完成 ${form.rounds} 轮 FedAvg 训练。`)
    } catch (error) {
      reportError('run', error)
    } finally {
      loading.run = false
    }
  }

  async function runExperiment() {
    if (!canRunTraining.value) {
      pushToast('warning', '参数还不完整', runDisabledReason.value || '请检查配置后再执行。')
      return
    }
    loading.run = true
    errors.run = ''
    try {
      activeRecord.value = await apiRequest('/module2/federated/experiments/run', {
        method: 'POST',
        body: JSON.stringify({
          dataset_name: form.dataset_name,
          features: form.features.length > 0 ? form.features : null,
          target_field: form.target_field || null,
          party_count: form.party_count,
          seed: form.seed,
          strategy: form.strategy,
          learning_rate: form.learning_rate,
          rounds: form.rounds,
          local_epochs: form.local_epochs,
          l2_lambda: form.l2_lambda,
          test_ratio: form.test_ratio,
        }),
      })
      partitionPreview.value = activeRecord.value.partition_preview
      trainingResult.value = activeRecord.value.result ?? null
      await loadRecords()
      pushToast('success', '实验保存成功', `已生成实验快照 ${activeRecord.value.experiment_id}。`)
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
      const payload = await apiRequest('/module2/federated/experiments/records')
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
      activeRecord.value = await apiRequest(`/module2/federated/experiments/records/${experimentId}`)
      partitionPreview.value = activeRecord.value.partition_preview
      trainingResult.value = activeRecord.value.result ?? null
      if (activeRecord.value.dataset_name !== form.dataset_name) {
        form.dataset_name = activeRecord.value.dataset_name
      }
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
    const lf = info.label_field
    const numerics = info.numeric_fields ?? []
    const candidates = numerics.filter((f) => f !== lf)

    if (!form.target_field || !numerics.includes(form.target_field)) {
      form.target_field = lf
    }
    if (form.features.length === 0 || form.features.some((f) => !numerics.includes(f))) {
      form.features = candidates.slice(0, 6)
    }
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
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  return {
    activePulseIndex,
    activeRecord,
    availableFields,
    canRunTraining,
    currentPerformance,
    currentResult,
    datasetInfo,
    datasets,
    errors,
    flTaskBrief,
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
    runTraining,
    toasts,
    trainingResult,
  }
})
