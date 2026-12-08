import { beforeEach, expect, it, vi } from 'vitest'
import { deferred, memoryStorage, reply, USER } from './helpers'

const fetchMock = vi.fn<typeof fetch>()
const view = (id: string) => ({ company_id: id, company_name: id, added_at: '2026-12-01T10:00:00Z', signal: null, unavailable_reason: 'upstream_error' })
const list = (...ids: string[]) => reply(200, { disclaimer: 'd', items: ids.map(view) })
const down = () => reply(502, { error: { code: 'upstream_error', message: 'down', request_id: 'r' } })

beforeEach(() => {
  vi.resetModules()
  fetchMock.mockReset()
  const storage = memoryStorage()
  storage.setItem('fo.session', JSON.stringify({ token: 't1', user: USER }))
  vi.stubGlobal('fetch', fetchMock)
  vi.stubGlobal('localStorage', storage)
})

const load = async () => ({
  fav: (await import('../src/features/signals/composables/useFavourites')).useFavourites(),
  session: (await import('../src/composables/useSession')).useSession(),
})
const ids = (fav: { items: { value: { company_id: string }[] } }) => fav.items.value.map((i) => i.company_id)

it('loads once, even when asked twice', async () => {
  fetchMock.mockImplementation(async () => list('Q1'))
  const { fav } = await load()
  await Promise.all([fav.load(), fav.load()])
  await fav.load()
  expect([fav.has('Q1'), fav.loaded.value, fetchMock.mock.calls.length]).toEqual([true, true, 1])
})

it('reports a failed load and can be retried', async () => {
  fetchMock.mockResolvedValueOnce(down()).mockResolvedValueOnce(list('Q1'))
  const { fav } = await load()
  await fav.load()
  expect([fav.loaded.value, fav.error.value?.status]).toEqual([false, 502])
  await fav.load()
  expect([fav.loaded.value, fav.error.value]).toEqual([true, null])
})

it('shows the star at once and takes it back when the server refuses', async () => {
  const { fav } = await load()
  const put = deferred<Response>()
  fetchMock.mockReturnValueOnce(put.promise)
  const adding = fav.add('Q2')
  expect(fav.has('Q2')).toBe(true)
  put.resolve(reply(409, { error: { code: 'favourites_limit_reached', message: 'at most 50', request_id: 'r' } }))
  await expect(adding).rejects.toMatchObject({ code: 'favourites_limit_reached' })
  expect(fav.has('Q2')).toBe(false)
})

it('removes at once and puts the item back in its place on failure', async () => {
  fetchMock.mockResolvedValueOnce(list('Q1', 'Q2', 'Q3')).mockResolvedValueOnce(down())
  const { fav } = await load()
  await fav.load()
  const removing = fav.remove('Q2')
  expect(ids(fav)).toEqual(['Q1', 'Q3'])
  await expect(removing).rejects.toMatchObject({ status: 502 })
  expect(ids(fav)).toEqual(['Q1', 'Q2', 'Q3'])
})

it('a removal made during a slow reload is not undone by its answer', async () => {
  const slow = deferred<Response>()
  fetchMock.mockResolvedValueOnce(list('Q1', 'Q2')).mockReturnValueOnce(slow.promise).mockResolvedValueOnce(reply(204))
  const { fav } = await load()
  await fav.load()
  const reloading = fav.load({ force: true })
  await fav.remove('Q1')
  slow.resolve(list('Q1', 'Q2'))
  await reloading
  expect([ids(fav), fav.has('Q1')]).toEqual([['Q2'], false])
})

it('signing out empties the list and ignores the late answer', async () => {
  const slow = deferred<Response>()
  fetchMock.mockReturnValueOnce(slow.promise)
  const { fav, session } = await load()
  const loading = fav.load()
  session.logout()
  slow.resolve(list('Q1'))
  await loading
  expect([ids(fav), fav.has('Q1'), fav.loaded.value]).toEqual([[], false, false])
})

it('changes a company one call at a time, so a removal cannot overtake its own add', async () => {
  const put = deferred<Response>()
  fetchMock.mockReturnValueOnce(put.promise)
  const { fav } = await load()
  const adding = fav.add('Q5')
  expect(fav.changing('Q5')).toBe(true)
  await fav.remove('Q5') // the server may answer a DELETE before this PUT, and keep the company
  expect([fetchMock.mock.calls.length, fav.has('Q5'), fav.changing('Q1')]).toEqual([1, true, false])
  put.resolve(reply(200, { company_id: 'Q5', company_name: null, added_at: '2026-12-01T10:00:00Z' }))
  await adding
  expect(fav.changing('Q5')).toBe(false)
})
