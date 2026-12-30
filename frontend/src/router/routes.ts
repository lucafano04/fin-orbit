import type { RouteRecordRaw } from 'vue-router'
import insurance from '@/features/insurance/routes'
import signals from '@/features/signals/routes'

// the pages of each area are in features/<area>/routes.ts
const pages: RouteRecordRaw[] = [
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
