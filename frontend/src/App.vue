<script setup>
import { MoonStar, History, LayoutDashboard, PlayCircle, SunMedium } from 'lucide-vue-next'
import { onMounted, ref } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import AppToast from './components/AppToast.vue'
import { useAnalysisStore } from './stores/analysis'

const route = useRoute()
const analysisStore = useAnalysisStore()
const theme = ref('light')

const navItems = [
  { to: '/', label: '总览', description: '查看数据集、切分与加密链路', icon: LayoutDashboard },
  { to: '/workspace', label: '实验工作台', description: '配置任务并运行联合计算', icon: PlayCircle },
  { to: '/records', label: '实验记录', description: '筛选、回看和对比历史快照', icon: History },
]

onMounted(async () => {
  initializeTheme()
  await analysisStore.init()
})

function initializeTheme() {
  const stored = window.localStorage.getItem('graduation-theme')
  theme.value = stored === 'dark' ? 'dark' : 'light'
  syncTheme()
}

function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
  window.localStorage.setItem('graduation-theme', theme.value)
  syncTheme()
}

function syncTheme() {
  document.documentElement.dataset.theme = theme.value
}
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-block">
        <p class="brand-kicker">毕业设计系统</p>
        <strong>模块一联合计算前端</strong>
      </div>
      <div class="topbar-actions">
        <nav class="topnav">
          <RouterLink
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="nav-link"
            :class="{ active: route.path === item.to }"
          >
            <component :is="item.icon" :size="18" class="nav-icon" />
            <div>
              <span>{{ item.label }}</span>
              <small>{{ item.description }}</small>
            </div>
          </RouterLink>
        </nav>
        <button class="theme-toggle" type="button" @click="toggleTheme">
          <SunMedium v-if="theme === 'dark'" :size="18" />
          <MoonStar v-else :size="18" />
        </button>
      </div>
    </header>

    <RouterView v-slot="{ Component }">
      <transition name="route-slide" mode="out-in">
        <component :is="Component" :key="route.path" />
      </transition>
    </RouterView>

    <AppToast :toasts="analysisStore.toasts" @dismiss="analysisStore.removeToast" />
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  padding: 24px 32px 32px;
}

.topbar {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  align-items: flex-start;
  margin-bottom: 24px;
}

.brand-block {
  min-width: 220px;
}

.brand-kicker {
  margin: 0 0 8px;
  color: var(--brand-amber);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.brand-block strong {
  color: var(--ink-title);
  font-size: 1.25rem;
}

.topbar-actions {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.topnav {
  display: grid;
  grid-template-columns: repeat(3, minmax(180px, 220px));
  gap: 12px;
}

.nav-link {
  display: grid;
  grid-template-columns: 18px 1fr;
  gap: 12px;
  padding: 14px 16px;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 18px;
  color: var(--ink-body);
  text-decoration: none;
  background: var(--surface-card);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(18px);
  transition: transform 0.2s ease, border-color 0.2s ease, background 0.2s ease;
}

.nav-link span {
  display: block;
  color: var(--ink-title);
  font-weight: 700;
}

.nav-link small {
  color: var(--ink-muted);
  line-height: 1.5;
}

.nav-link:hover,
.nav-link.active {
  transform: translateY(-2px);
}

.nav-link.active {
  border-color: rgba(29, 78, 216, 0.22);
  background: var(--surface-success);
}

.nav-icon,
.theme-toggle :deep(svg) {
  color: var(--ink-title);
}

.theme-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(148, 163, 184, 0.18);
  padding: 14px 16px;
  border-radius: 18px;
  background: var(--surface-card);
  box-shadow: var(--shadow-soft);
  font: inherit;
  font-weight: 700;
  cursor: pointer;
  backdrop-filter: blur(18px);
}

.route-slide-enter-active,
.route-slide-leave-active {
  transition: opacity 0.24s ease, transform 0.24s ease;
}

.route-slide-enter-from,
.route-slide-leave-to {
  opacity: 0;
  transform: translateY(12px);
}

@media (max-width: 1120px) {
  .topbar {
    flex-direction: column;
  }

  .topbar-actions {
    width: 100%;
    flex-direction: column;
  }

  .topnav {
    width: 100%;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .app-shell {
    padding: 18px;
  }

  .topnav {
    grid-template-columns: 1fr;
  }
}
</style>
