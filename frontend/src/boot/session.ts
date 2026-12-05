import { defineBoot } from '#q-app'
import { onSessionExpired, restoreSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'

export default defineBoot(({ router }) => {
  // A refused token: go to sign in, and come back afterwards. The check made at start (/auth/me) only moves the user
  // away from a page that needs an account.
  onSessionExpired((path) => {
    void router.isReady().then(() => {
      const current = router.currentRoute.value
      if (path !== '/auth/me' || current.meta.requiresAuth) void router.replace(loginLocation(current.fullPath))
    })
  })
  void restoreSession() // not awaited: the app does not wait for the server to show itself
})
