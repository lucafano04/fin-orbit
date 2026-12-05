import { defineRouter } from '#q-app'
import { createMemoryHistory, createRouter, createWebHashHistory, createWebHistory } from 'vue-router'
import { useSession } from '@/composables/useSession'
import { recoverFailedPageLoad } from './recover'
import { loginLocation } from './redirect'
import routes from './routes'

export default defineRouter(() => {
  const createHistory = import.meta.env.QUASAR_SERVER
    ? createMemoryHistory
    : import.meta.env.QUASAR_VUE_ROUTER_MODE === 'history' ? createWebHistory : createWebHashHistory

  const router = createRouter({
    scrollBehavior: () => ({ left: 0, top: 0 }),
    routes,
    // change it in quasar.config.ts (build.vueRouterMode), not here
    history: createHistory(import.meta.env.QUASAR_VUE_ROUTER_BASE),
  })

  router.beforeEach((to) => (to.meta.requiresAuth && !useSession().isLoggedIn.value ? loginLocation(to.fullPath) : true))
  recoverFailedPageLoad(router, (path) => window.location.assign(path))

  return router
})
