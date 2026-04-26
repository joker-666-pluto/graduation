import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'overview',
      component: () => import('../pages/OverviewPage.vue'),
    },
    {
      path: '/workspace',
      name: 'workspace',
      component: () => import('../pages/WorkspacePage.vue'),
    },
    {
      path: '/records',
      name: 'records',
      component: () => import('../pages/RecordsPage.vue'),
    },
  ],
})

export default router
