import type { RouteRecordRaw } from 'vue-router'

export default [
  { path: '/insurance', component: () => import('./pages/InsurancePage.vue'), meta: { nav: { label: 'Insurance', icon: 'shield' } } },
  { path: '/insurance/quote', component: () => import('./pages/QuotePage.vue') },
  {
    path: '/insurance/policies',
    component: () => import('./pages/PoliciesPage.vue'),
    meta: { requiresAuth: true, nav: { label: 'My Policies', icon: 'description', account: true } },
  },
] satisfies RouteRecordRaw[]
