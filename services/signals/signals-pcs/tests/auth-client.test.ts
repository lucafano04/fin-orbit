import { describe, expect, it } from 'vitest'
import { authClient } from '../src/clients/auth.ts'
import { loadConfig } from '../src/config.ts'
import { createHttp } from '../src/http.ts'

const cfg = loadConfig({ AUTH_SERVICE_URL: 'http://auth.test' })
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })
const me = { id: '550e8400-e29b-41d4-a716-446655440000', display_name: 'Samantha', username: 'sam', avatar_url: null, created_at: '2026-11-22T18:30:00Z' }

function client(answer: (url: string, init?: RequestInit) => Response | Promise<Response>) {
  const seen: { url: string; headers: Headers }[] = []
  const http = createHttp(async (url, init) => (seen.push({ url: String(url), headers: new Headers(init?.headers) }), answer(String(url), init)))
  return { auth: authClient(http, cfg), seen }
}

describe('authClient.identify', () => {
  it('forwards the caller header (and the request id) to GET /me and returns the user uuid', async () => {
    const { auth, seen } = client(() => json(me))
    expect(await auth.identify('Bearer abc.def.ghi', 'rid-1')).toEqual({ id: me.id, display_name: 'Samantha' })
    expect(seen).toHaveLength(1)
    expect(seen[0].url).toBe('http://auth.test/me')
    expect(seen[0].headers.get('authorization')).toBe('Bearer abc.def.ghi')
    expect(seen[0].headers.get('x-request-id')).toBe('rid-1')
  })

  it('without a header it answers null without calling auth-service', async () => {
    const { auth, seen } = client(() => json(me))
    expect(await auth.identify(undefined, 'rid')).toBeNull()
    expect(await auth.identify('', 'rid')).toBeNull()
    expect(seen).toEqual([])
  })

  it.each([[401], [403], [404]])('auth-service answering %i means "not logged in" (null)', async (status) => {
    const { auth } = client(() => json({ detail: 'nope' }, status))
    expect(await auth.identify('Bearer x', 'rid')).toBeNull()
  })

  it.each([
    ['a 500', () => json({}, 500), 'auth-service responded 500'],
    ['a network failure', () => { throw new TypeError('fetch failed') }, 'auth-service unreachable'],
    ['a payload without id', () => json({ display_name: 'x' }), 'auth-service returned an unexpected payload'],
    ['a non-string id', () => json({ id: 42 }), 'auth-service returned an unexpected payload'],
  ])('%s is an UpstreamError, not a 401', async (_n, answer, message) => {
    const { auth } = client(answer)
    await expect(auth.identify('Bearer x', 'rid')).rejects.toMatchObject({ message, statusCode: 502 })
  })
})
