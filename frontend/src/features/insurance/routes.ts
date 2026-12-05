import type { RouteRecordRaw } from 'vue-router'

// Insurance area (Dev A): add the pages here. meta.nav puts one in the menu, meta.requiresAuth asks for an account.
export default [
  { path: '/insurance', component: () => import('./pages/InsurancePage.vue'), meta: { nav: { label: 'Insurance', icon: 'shield' } } },
] satisfies RouteRecordRaw[]
