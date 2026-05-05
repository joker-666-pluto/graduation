<script setup>
import { History, LayoutDashboard, MoonStar, PlayCircle, SunMedium, Network, FlaskConical } from 'lucide-vue-next'
import { onMounted, ref } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import AppToast from './components/AppToast.vue'
import { useAnalysisStore } from './stores/analysis'
import { useFLStore } from './stores/fl'

const route = useRoute()
const analysisStore = useAnalysisStore()
const flStore = useFLStore()
const theme = ref('light')

const module1NavItems = [
  { to: '/', label: '总览', description: '查看数据集、切分与加密链路', icon: LayoutDashboard },
  { to: '/workspace', label: '实验工作台', description: '配置任务并运行联合计算', icon: PlayCircle },
  { to: '/records', label: '实验记录', description: '筛选、回看和对比历史快照', icon: History },
]

const module2NavItems = [
  { to: '/fl', label: '总览', description: '查看联邦学习数据与训练链路', icon: LayoutDashboard },
  { to: '/fl/workspace', label: '联邦训练', description: '配置 FedAvg 参数并启动训练', icon: Network },
  { to: '/fl/records', label: '实验记录', description: '查看联邦学习实验快照', icon: FlaskConical },
]

function isModule2Route() {
  return route.path.startsWith('/fl')
}

onMounted(async () => {
  initializeTheme()
  await Promise.all([analysisStore.init(), flStore.init()])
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
        <strong>隐私保护联合计算与联邦学习</strong>
      </div>
      <div class="topbar-actions">
        <nav class="topnav">
          <div class="nav-group">
            <p class="nav-group-label">模块一 · 联合计算</p>
            <div class="nav-group-items">
              <RouterLink
                v-for="item in module1NavItems"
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
            </div>
          </div>
          <div class="nav-group">
            <p class="nav-group-label">模块二 · 联邦学习</p>
            <div class="nav-group-items">
              <RouterLink
                v-for="item in module2NavItems"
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
            </div>
          </div>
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

    <AppToast :toasts="[...analysisStore.toasts, ...flStore.toasts]" @dismiss="(id) => { analysisStore.removeToast(id); flStore.removeToast(id) }" />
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
  display: flex;
  gap: 20px;
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-group-label {
  margin: 0;
  padding: 0 4px;
  color: var(--ink-muted);
  font-size: 0.82rem;
  font-weight: 600;
  letter-spacing: 0.06em;
}

.nav-group-items {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 200px));
  gap: 10px;
}

.nav-link {
  display: grid;
  grid-template-columns: 18px 1fr;
  gap: 10px;
  padding: 12px 14px;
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
    flex-direction: column;
    gap: 16px;
  }

  .nav-group-items {
    grid-template-columns: repeat(auto-fit, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .app-shell {
    padding: 18px;
  }

  .nav-group-items {
    grid-template-columns: 1fr;
  }
}
</style>
