import type { Router } from 'vue-router'

// A deploy replaces the hashed files: a tab opened before it cannot open a page it has not loaded yet, and the click
// would do nothing. Loading that page from the server brings the new app.
export function recoverFailedPageLoad(router: Router, load: (path: string) => void): void {
  router.onError((_error, to, from) => {
    // from nowhere = the first load: the page has just come from the server, loading it again would loop
    if (from.matched.length > 0) load(to.fullPath)
  })
}
