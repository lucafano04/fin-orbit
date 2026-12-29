import { describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { recoverFailedPageLoad } from '../src/router/recover'

const page = { render: () => null }
// what opening a page does once a deploy has removed its file from the server
const gone = () => Promise.reject(new Error('Failed to fetch dynamically imported module'))

function setup() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: '/', component: page }, { path: '/profile', component: gone }],
  })
  const load = vi.fn()
  recoverFailedPageLoad(router, load)
  return { router, load }
}

describe('a page whose file is gone', () => {
  it('is loaded from the server when reached from a page already open', async () => {
    const { router, load } = setup()
    await router.push('/')
    await router.push('/profile?tab=1').catch(() => {})
    expect(load).toHaveBeenCalledExactlyOnceWith('/profile?tab=1')
  })

  it('is not loaded again when it fails on the first load, which would loop', async () => {
    const { router, load } = setup()
    await router.push('/profile').catch(() => {})
    expect(load).not.toHaveBeenCalled()
  })
})
