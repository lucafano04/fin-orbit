import { describe, expect, it } from 'vitest'
import { createHttp } from '../src/http.ts'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })
const opts = { reqId: 'rid-1', timeoutMs: 1000 }

describe('createHttp', () => {
  it('forwards X-Request-Id, sends JSON bodies and parses JSON answers', async () => {
    let seen: { url: string; method?: string; headers: Headers; body?: unknown } | undefined
    const http = createHttp(async (url, init) => ((seen = { url: String(url), method: init?.method, headers: new Headers(init?.headers), body: init?.body }), json({ ok: 1 })))
    expect(await http('svc', 'http://svc/x', { ...opts, method: 'POST', body: { text: 'a' } })).toEqual({ ok: 1 })
    expect(seen).toMatchObject({ url: 'http://svc/x', method: 'POST', body: '{"text":"a"}' })
    expect(seen!.headers.get('x-request-id')).toBe('rid-1')
    expect(seen!.headers.get('content-type')).toBe('application/json')
  })

  it('a GET carries no body and no content-type', async () => {
    let headers: Headers | undefined
    await createHttp(async (_u, init) => ((headers = new Headers(init?.headers)), json({})))('svc', 'http://svc/x', opts)
    expect(headers!.get('content-type')).toBeNull()
  })

  it('passes extra headers, but the request id and content-type stay ours', async () => {
    let headers: Headers | undefined
    await createHttp(async (_u, init) => ((headers = new Headers(init?.headers)), json({})))('svc', 'http://svc/x', { ...opts, headers: { authorization: 'Bearer t', 'x-request-id': 'spoofed' }, body: {} })
    expect([headers!.get('authorization'), headers!.get('x-request-id'), headers!.get('content-type')]).toEqual(['Bearer t', 'rid-1', 'application/json'])
  })

  it('a 204 (no content) answers null instead of failing to parse', async () => {
    expect(await createHttp(async () => new Response(null, { status: 204 }))('svc', 'http://svc/x', { ...opts, method: 'DELETE' })).toBeNull()
  })

  it('404 is null only when asked (cache miss), otherwise an upstream error', async () => {
    const http = createHttp(async () => json({ error: {} }, 404))
    expect(await http('data', 'http://d/x', { ...opts, nullOn: [404] })).toBeNull()
    await expect(http('data', 'http://d/x', opts)).rejects.toMatchObject({ message: 'data responded 404', statusCode: 502 })
  })

  it.each([
    ['an HTTP 500', async () => json({}, 500), 'svc responded 500'],
    ['a network failure', async () => { throw new TypeError('fetch failed') }, 'svc unreachable'],
    ['a timeout', async () => { throw Object.assign(new Error('t'), { name: 'TimeoutError' }) }, 'svc timed out'],
    ['a non-JSON body', async () => new Response('<html>'), 'svc returned an unreadable response'],
  ])('%s -> UpstreamError naming the service', async (_n, fetchImpl, message) => {
    await expect(createHttp(fetchImpl)('svc', 'http://svc/x', opts)).rejects.toMatchObject({ message, statusCode: 502 })
  })
})
