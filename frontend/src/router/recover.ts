import type { Router } from 'vue-router'

// After a deploy the old js files are gone and the links of an open tab stop working: reload the page
export function recoverFailedPageLoad(router: Router, load: (path: string) => void): void {
  router.onError((_error, to, from) => {
    // first load, reloading would loop
    if (from.matched.length > 0) load(to.fullPath)
  })
}
