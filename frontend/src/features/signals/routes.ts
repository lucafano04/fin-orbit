import type { RouteRecordRaw } from 'vue-router'

// Signals area (Dev B)
export default [
  { path: '/companies', component: () => import('./pages/TopCompaniesPage.vue'), meta: { nav: { label: 'Top companies', icon: 'leaderboard' } } },
] satisfies RouteRecordRaw[]
