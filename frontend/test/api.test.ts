import { beforeEach, expect, it, vi } from 'vitest'
import { api, ApiError, configureApi } from '../src/boot/api'
import { reply } from './helpers'

const fetchMock = vi.fn<typeof fetch>()
const unauthorized = vi.fn<(path: string) => void>()
let token: string | null
const failure = (p: Promise<unknown>) => p.then(() => { throw new Error('expected a failure') }, (e: unknown) => e as ApiError)
beforeEach(() => {
  token = null; fetchMock.mockReset(); unauthorized.mockReset()
  vi.stubGlobal('fetch', fetchMock)
  configureApi({ getToken: () => token, onUnauthorized: unauthorized })
})

it('calls /api + path with the Bearer and a JSON body', async () => {
  token = 't1'; fetchMock.mockResolvedValue(reply(200, { ok: 1 }))
  expect(await api('/auth/telegram', { method: 'POST', body: { id_token: 'x' } })).toEqual({ ok: 1 })
  expect(fetchMock.mock.calls[0]![0]).toBe('/api/auth/telegram')
  expect(fetchMock.mock.calls[0]![1]).toMatchObject({ method: 'POST', body: '{"id_token":"x"}', headers: { Authorization: 'Bearer t1', 'Content-Type': 'application/json' } })
})
it('sends neither Authorization nor Content-Type without session and body', async () => {
  fetchMock.mockResolvedValue(reply(200, {})); await api('/signals/signals/top?limit=10')
  expect(Object.keys(fetchMock.mock.calls[0]![1]!.headers as object)).toEqual(['Accept'])
})
it('204 gives undefined', async () => {
  fetchMock.mockResolvedValue(reply(204))
  expect(await api('/signals/favourites/Q1', { method: 'DELETE' })).toBeUndefined()
})
it.each([
  [422, { error: { code: 'birth_date_unknown', message: 'no birth date', request_id: 'r1' } }, 'birth_date_unknown', 'no birth date', 'r1'],
  [401, { detail: 'Invalid token' }, 'http_error', 'Invalid token', undefined],
  [422, { detail: [{ msg: 'x' }] }, 'http_error', 'HTTP 422', undefined],
  [504, '<html>Gateway Time-out</html>', 'http_error', 'HTTP 504', undefined],
])('reads a %i error', async (status, body, code, message, requestId) => {
  fetchMock.mockResolvedValue(reply(status, body))
  const e = await failure(api('/x'))
  expect([e.status, e.code, e.message, e.requestId]).toEqual([status, code, message, requestId])
})
it('a 200 that is not JSON is an error, not an empty result', async () => {
  fetchMock.mockResolvedValue(reply(200, '<!DOCTYPE html>'))
  expect(await failure(api('/insurance/x'))).toMatchObject({ status: 200, code: 'invalid_response' })
})
it('no answer at all is status 0, code network', async () => {
  fetchMock.mockRejectedValue(new TypeError('fetch failed'))
  expect(await failure(api('/auth/me'))).toMatchObject({ status: 0, code: 'network' })
})
it('reports a 401 only when a token was sent', async () => {
  fetchMock.mockImplementation(async () => reply(401, { detail: 'expired' }))
  await failure(api('/auth/telegram')); expect(unauthorized).not.toHaveBeenCalled()
  token = 't1'; await failure(api('/signals/favourites'))
  expect(unauthorized.mock.calls).toEqual([['/signals/favourites']])
})
it('ignores a late 401 for a token that is not the current one', async () => {
  token = 'old'
  fetchMock.mockImplementation(async () => { token = 'new'; return reply(401, { detail: 'expired' }) })
  await failure(api('/signals/favourites'))
  expect(unauthorized).not.toHaveBeenCalled()
})
