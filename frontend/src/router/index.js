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
    {
      path: '/fl',
      name: 'fl-overview',
      component: () => import('../pages/FLOverviewPage.vue'),
    },
    {
      path: '/fl/workspace',
      name: 'fl-workspace',
      component: () => import('../pages/FLWorkspacePage.vue'),
    },
    {
      path: '/fl/records',
      name: 'fl-records',
      component: () => import('../pages/FLRecordsPage.vue'),
    },
  ],
})

export default router
