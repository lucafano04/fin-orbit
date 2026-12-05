import type { RouteRecordRaw } from 'vue-router'

// Signals area (Dev B)
export default [
  { path: '/companies', component: () => import('./pages/TopCompaniesPage.vue'), meta: { nav: { label: 'Top companies', icon: 'leaderboard' } } },
  { path: '/companies/:id', component: () => import('./pages/CompanyPage.vue') },
] satisfies RouteRecordRaw[]
