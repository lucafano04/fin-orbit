import type { RouteRecordRaw } from 'vue-router'
import insurance from '@/features/insurance/routes'
import signals from '@/features/signals/routes'

// Each area lists its own pages in features/<area>/routes.ts, with absolute paths. meta.nav puts a page in the menu and
// meta.requiresAuth protects it: nothing else has to change here.
const pages: RouteRecordRaw[] = [
  // the home page belongs to no area: it is the choice between them
  { path: '/', component: () => import('@/pages/HomePage.vue') },
  ...signals,
  ...insurance,
  { path: '/login', component: () => import('@/pages/LoginPage.vue') },
  { path: '/profile', component: () => import('@/pages/ProfilePage.vue'), meta: { requiresAuth: true } },
]

export const navItems = pages.flatMap((page) => (page.meta?.nav ? [{ path: page.path, ...page.meta.nav }] : []))

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [...pages, { path: '/:pathMatch(.*)*', component: () => import('@/pages/NotFoundPage.vue') }],
  },
]

export default routes
