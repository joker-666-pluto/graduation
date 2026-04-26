import { datasetLabels, fieldLabels, strategyLabels } from '../constants/analysis'

export function formatNumber(value, digits = 6) {
  if (typeof value !== 'number' || Number.isNaN(value)) {
    return '-'
  }
  return value.toLocaleString('zh-CN', {
    maximumFractionDigits: digits,
  })
}

export function formatMs(value) {
  if (typeof value !== 'number') {
    return '-'
  }
  return value.toFixed(4)
}

export function formatDate(value) {
  if (!value) {
    return '-'
  }
  return value.replace('T', ' ')
}

export function datasetLabel(name) {
  const label = datasetLabels[name]
  return label ? `${name}（${label}）` : name
}

export function strategyLabel(strategy) {
  const label = strategyLabels[strategy]
  return label ? `${strategy}（${label}）` : strategy
}

export function fieldLabel(datasetName, fieldName) {
  const label = fieldLabels[datasetName]?.[fieldName]
  return label ? `${fieldName}（${label}）` : fieldName
}
