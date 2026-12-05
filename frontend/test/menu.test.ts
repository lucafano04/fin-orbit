import { expect, it } from 'vitest'
import type { RouteRecordRaw } from 'vue-router'
import signals from '../src/features/signals/routes'

it('offers Favourites in the account menu, which only a signed-in user has', () => {
  const routes: RouteRecordRaw[] = signals
  expect(routes.find((route) => route.path === '/favourites')?.meta).toMatchObject({
    requiresAuth: true,
    nav: { label: 'Favourites', account: true },
  })
})
