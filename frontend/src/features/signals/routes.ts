import type { RouteRecordRaw } from 'vue-router'

// Signals area (Dev B)
export default [
  { path: '/', component: () => import('./pages/TopCompaniesPage.vue'), meta: { nav: { label: 'Top companies', icon: 'leaderboard' } } },
] satisfies RouteRecordRaw[]
