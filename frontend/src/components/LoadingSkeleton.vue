<template>
  <div class="skeleton-shell">
    <div class="skeleton-line lg"></div>
    <div class="skeleton-line md"></div>
    <div class="skeleton-grid">
      <div class="skeleton-card" v-for="index in 4" :key="index"></div>
    </div>
    <div class="skeleton-table"></div>
  </div>
</template>

<style scoped>
.skeleton-shell {
  display: grid;
  gap: 14px;
}

.skeleton-line,
.skeleton-card,
.skeleton-table {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
  background: var(--surface-soft-alt);
}

.skeleton-line::after,
.skeleton-card::after,
.skeleton-table::after {
  content: '';
  position: absolute;
  inset: 0;
  transform: translateX(-100%);
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.72), transparent);
  animation: shimmer 1.5s infinite;
}

.skeleton-line.lg {
  height: 24px;
  width: min(260px, 100%);
}

.skeleton-line.md {
  height: 14px;
  width: min(420px, 100%);
}

.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
}

.skeleton-card {
  height: 96px;
}

.skeleton-table {
  height: 220px;
}

@keyframes shimmer {
  to {
    transform: translateX(100%);
  }
}
</style>
