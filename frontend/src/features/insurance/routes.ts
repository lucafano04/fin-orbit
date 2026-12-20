import type { RouteRecordRaw } from 'vue-router'

// Insurance area (Dev A): add the pages here. meta.nav puts one in the menu, meta.requiresAuth asks for an account.
export default [
  { path: '/insurance', component: () => import('./pages/InsurancePage.vue'), meta: { nav: { label: 'Insurance', icon: 'shield' } } },
  { path: '/insurance/quote', component: () => import('./pages/QuotePage.vue') },
  {
    path: '/insurance/policies',
    component: () => import('./pages/PoliciesPage.vue'),
    meta: { requiresAuth: true, nav: { label: 'My Policies', icon: 'description', account: true } },
  },
] satisfies RouteRecordRaw[]
