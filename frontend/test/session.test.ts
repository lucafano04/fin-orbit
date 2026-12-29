import { beforeEach, expect, it, vi } from 'vitest'
import { safeRedirect } from '../src/router/redirect'
import { memoryStorage, reply, USER } from './helpers'

const fetchMock = vi.fn<typeof fetch>()
let storage: ReturnType<typeof memoryStorage>
const saved = () => storage.setItem('fo.session', JSON.stringify({ token: 't1', user: USER }))
const login = reply.bind(null, 200, { access_token: 't9', token_type: 'bearer', user: USER })
// il modulo legge localStorage quando viene caricato: ogni test lo importa da capo
const load = () => import('../src/composables/useSession')
beforeEach(() => {
  vi.resetModules(); fetchMock.mockReset(); storage = memoryStorage()
  vi.stubGlobal('fetch', fetchMock); vi.stubGlobal('localStorage', storage)
})

it('login stores token and user under fo.session; logout removes them', async () => {
  fetchMock.mockImplementation(async () => login())
  const s = (await load()).useSession()
  await s.loginWithTelegram('id-token-123')
  expect(fetchMock.mock.calls[0]![0]).toBe('/api/auth/telegram')
  expect(JSON.parse(storage.map.get('fo.session')!)).toEqual({ token: 't9', user: USER })
  expect(s.isLoggedIn.value).toBe(true)
  s.logout()
  expect([s.isLoggedIn.value, storage.map.has('fo.session')]).toEqual([false, false])
})
it.each([[401, false], [404, false], [500, true]])('restore answered %i leaves logged in = %s', async (status, kept) => {
  saved(); fetchMock.mockResolvedValue(reply(status, { detail: 'x' }))
  const m = await load(); await m.restoreSession()
  expect(m.useSession().isLoggedIn.value).toBe(kept)
})
it('restore keeps the session when the server cannot be reached', async () => {
  saved(); fetchMock.mockRejectedValue(new TypeError('offline'))
  const m = await load(); await m.restoreSession()
  expect(m.useSession().isLoggedIn.value).toBe(true)
})
it('restore refreshes the stored user', async () => {
  saved(); fetchMock.mockResolvedValue(reply(200, { ...USER, display_name: 'Ada L.' }))
  const m = await load(); await m.restoreSession()
  expect(m.useSession().user.value?.display_name).toBe('Ada L.')
})
it('restore answering after a logout does not bring the session back', async () => {
  saved(); const m = await load()
  fetchMock.mockImplementation(async () => { m.useSession().logout(); return reply(200, USER) })
  await m.restoreSession()
  expect(m.useSession().isLoggedIn.value).toBe(false)
})
it.each(['not json', '{"token":5}', '{"token":"t"}', 'null'])('a broken stored value %s means logged out', async (raw) => {
  storage.setItem('fo.session', raw)
  expect((await load()).useSession().isLoggedIn.value).toBe(false)
})
it('a storage that throws does not break login and logout', async () => {
  const boom = () => { throw new Error('denied') }
  vi.stubGlobal('localStorage', { getItem: boom, setItem: boom, removeItem: boom })
  fetchMock.mockImplementation(async () => login())
  const s = (await load()).useSession()
  await s.loginWithTelegram('id-token-123'); expect(s.isLoggedIn.value).toBe(true)
  s.logout(); expect(s.isLoggedIn.value).toBe(false)
})
it('two 401 on private calls clear the session and tell the app once', async () => {
  saved(); fetchMock.mockImplementation(async () => reply(401, { detail: 'expired' }))
  const m = await load(); const { api } = await import('../src/boot/api')
  const expired = vi.fn(); m.onSessionExpired(expired)
  await Promise.allSettled([api('/signals/favourites'), api('/signals/favourites')])
  expect(m.useSession().isLoggedIn.value).toBe(false)
  expect(expired.mock.calls).toEqual([['/signals/favourites']])
})
it.each([
  ['/favourites', '/favourites'], ['/companies/Q312?x=1', '/companies/Q312?x=1'],
  ['//evil.example', '/'], ['/\\evil.example', '/'], ['/\t/evil.example', '/'],
  ['https://evil.example', '/'], ['/login?redirect=/x', '/'], [undefined, '/'], [['/a'], '/'],
])('safeRedirect(%j) is %s', (input, out) => expect(safeRedirect(input)).toBe(out))
