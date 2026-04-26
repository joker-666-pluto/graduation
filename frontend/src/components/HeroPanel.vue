<script setup>
defineProps({
  eyebrow: String,
  title: String,
  description: String,
  stats: {
    type: Array,
    default: () => [],
  },
})
</script>

<template>
  <section class="hero-panel">
    <div class="hero-copy-block">
      <p class="eyebrow">{{ eyebrow }}</p>
      <h1>{{ title }}</h1>
      <p class="hero-copy">{{ description }}</p>
    </div>
    <div class="hero-stats">
      <article v-for="stat in stats" :key="stat.label" :class="['hero-stat', `accent-${stat.accent}`]">
        <span>{{ stat.label }}</span>
        <strong>{{ stat.value }}</strong>
        <small>{{ stat.hint }}</small>
      </article>
    </div>
  </section>
</template>

<style scoped>
.hero-panel {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  padding: 28px 32px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: var(--radius-panel);
  background: var(--surface-card);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(20px);
}

.eyebrow {
  margin: 0 0 10px;
  color: var(--brand-amber);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

h1 {
  margin: 0;
  color: var(--ink-title);
  font-size: clamp(2.5rem, 3vw, 4.25rem);
  line-height: 0.98;
}

.hero-copy {
  max-width: 760px;
  margin: 16px 0 0;
  color: var(--ink-body);
  font-size: 1rem;
  line-height: 1.85;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(120px, 1fr));
  gap: 14px;
  min-width: min(100%, 390px);
}

.hero-stat {
  padding: 18px;
  border-radius: 22px;
  background: var(--surface-accent);
}

.hero-stat span,
.hero-stat small {
  color: var(--ink-muted);
}

.hero-stat strong {
  display: block;
  margin: 10px 0 8px;
  color: var(--ink-strong);
  font-size: 1.5rem;
}

.accent-blue {
  box-shadow: inset 0 0 0 1px rgba(59, 130, 246, 0.12);
}

.accent-green {
  box-shadow: inset 0 0 0 1px rgba(16, 185, 129, 0.12);
}

.accent-amber {
  box-shadow: inset 0 0 0 1px rgba(245, 158, 11, 0.12);
}

@media (max-width: 760px) {
  .hero-panel {
    flex-direction: column;
    padding: 24px;
  }

  .hero-stats {
    grid-template-columns: 1fr;
  }
}
</style>
