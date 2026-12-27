import { beforeEach, expect, it, vi } from 'vitest'
import { authAvailable } from '../src/composables/useSession'
import { reply } from './helpers'

const fetchMock = vi.fn<typeof fetch>()
beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})

it('asks the auth service itself whether it is up', async () => {
  fetchMock.mockResolvedValue(reply(200, { status: 'ok' }))
  expect(await authAvailable()).toBe(true)
  expect(fetchMock.mock.calls[0]?.[0]).toBe('/api/auth/health')
})

it.each([
  ['nginx answers 502 while the service starts', async () => reply(502, '<html>Bad Gateway</html>')],
  ['the answer is a page, not the service', async () => reply(200, '<!doctype html>')],
  ['nothing answers', async () => Promise.reject(new TypeError('offline'))],
])('says no when %s', async (_, answer) => {
  fetchMock.mockImplementation(answer)
  expect(await authAvailable()).toBe(false)
})
