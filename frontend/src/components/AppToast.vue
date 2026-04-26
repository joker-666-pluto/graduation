<script setup>
import { AlertCircle, CheckCircle2, Info, TriangleAlert, X } from 'lucide-vue-next'

defineProps({
  toasts: {
    type: Array,
    default: () => [],
  },
})

defineEmits(['dismiss'])

function iconFor(type) {
  if (type === 'success') return CheckCircle2
  if (type === 'error') return AlertCircle
  if (type === 'warning') return TriangleAlert
  return Info
}
</script>

<template>
  <transition-group name="toast-slide" tag="div" class="toast-stack" aria-live="polite" aria-atomic="true">
    <article
      v-for="toast in toasts"
      :key="toast.id"
      class="toast-item"
      :class="`toast-${toast.type}`"
    >
      <component :is="iconFor(toast.type)" :size="18" class="toast-icon" />
      <div class="toast-content">
        <strong>{{ toast.title }}</strong>
        <p>{{ toast.message }}</p>
      </div>
      <button type="button" class="toast-close" @click="$emit('dismiss', toast.id)">
        <X :size="16" />
      </button>
    </article>
  </transition-group>
</template>

<style scoped>
.toast-stack {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 40;
  display: grid;
  gap: 12px;
  width: min(360px, calc(100vw - 24px));
}

.toast-item {
  display: grid;
  grid-template-columns: 18px 1fr auto;
  gap: 14px;
  padding: 16px 18px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 18px;
  background: var(--surface-card-strong);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(16px);
}

.toast-item strong {
  display: block;
  color: var(--ink-strong);
}

.toast-item p {
  margin: 6px 0 0;
  color: var(--ink-muted);
  line-height: 1.6;
}

.toast-icon {
  margin-top: 2px;
}

.toast-success {
  border-color: rgba(16, 185, 129, 0.35);
}

.toast-success .toast-icon {
  color: #10b981;
}

.toast-error {
  border-color: rgba(239, 68, 68, 0.3);
}

.toast-error .toast-icon {
  color: #ef4444;
}

.toast-warning {
  border-color: rgba(245, 158, 11, 0.3);
}

.toast-warning .toast-icon {
  color: #f59e0b;
}

.toast-info {
  border-color: rgba(59, 130, 246, 0.3);
}

.toast-info .toast-icon {
  color: #3b82f6;
}

.toast-close {
  align-self: start;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 0;
  padding: 6px;
  border-radius: 999px;
  color: var(--ink-muted);
  background: var(--surface-muted);
  cursor: pointer;
}

.toast-slide-enter-active,
.toast-slide-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}

.toast-slide-enter-from,
.toast-slide-leave-to {
  opacity: 0;
  transform: translateX(18px);
}

@media (max-width: 760px) {
  .toast-stack {
    top: 12px;
    right: 12px;
    left: 12px;
    width: auto;
  }
}
</style>
