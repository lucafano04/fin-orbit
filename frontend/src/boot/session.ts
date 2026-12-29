import { defineBoot } from '#q-app'
import { onSessionExpired, restoreSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'

export default defineBoot(({ router }) => {
  // token refused: login and then back here
  onSessionExpired((path) => {
    void router.isReady().then(() => {
      const current = router.currentRoute.value
      if (path !== '/auth/me' || current.meta.requiresAuth) void router.replace(loginLocation(current.fullPath))
    })
  })
  void restoreSession()
})
