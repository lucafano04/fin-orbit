import { readFileSync } from 'node:fs'
import { beforeAll, describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { dailyClient, parseDaily } from '../src/horoscope.ts'
import { SIGNS } from '../src/signs.ts'
import { UpstreamError } from '../src/upstream-error.ts'

const payload = (over: Record<string, unknown> = {}) => ({ data: { date: '2026-11-27', period: 'daily', sign: 'Aries', horoscope: ' A busy day ahead. ', ...over } })
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } })

describe('parseDaily', () => {
  it('normalises the source payload (lowercase sign, trimmed text)', () => {
    expect(parseDaily(payload(), 'aries')).toEqual({ sign: 'aries', period: 'daily', date: '2026-11-27', text: 'A busy day ahead.' })
  })

  it.each([
    ['null body', null],
    ['no data', {}],
    ['empty text', payload({ horoscope: '   ' })],
    ['non-string text', payload({ horoscope: 42 })],
    ['bad date', payload({ date: '27/11/2026' })],
    ['weekly instead of daily', payload({ period: 'weekly' })],
    ['a different sign', payload({ sign: 'Leo' })],
  ])('rejects %s as an unexpected payload', (_name, body) => {
    expect(() => parseDaily(body, 'aries')).toThrow(UpstreamError)
  })
})

describe('dailyClient', () => {
  it('calls the source with the sign and a User-Agent', async () => {
    let seen: { url: string; ua: string | null } | undefined
    const client = dailyClient({
      baseUrl: 'http://source.test',
      userAgent: 'test-agent',
      fetchImpl: async (url, init) => ((seen = { url: String(url), ua: new Headers(init?.headers).get('user-agent') }), json(payload())),
    })
    expect((await client('aries')).text).toBe('A busy day ahead.')
    expect(seen).toEqual({ url: 'http://source.test/api/v1/get-horoscope/daily?sign=aries', ua: 'test-agent' })
  })

  it.each([
    ['an HTTP error', async () => json({ error: 'x' }, 500), 'horoscope source responded 500'],
    ['a network failure', async () => { throw new TypeError('fetch failed') }, 'horoscope source unreachable'],
    ['a timeout', async () => { throw Object.assign(new Error('t'), { name: 'TimeoutError' }) }, 'horoscope source timed out'],
    ['a non-JSON body', async () => new Response('<html>', { status: 200 }), 'horoscope source returned an unreadable response'],
    ['a wrong payload', async () => json({ data: {} }), 'horoscope source returned an unexpected payload'],
  ])('maps %s to UpstreamError', async (_name, fetchImpl, message) => {
    await expect(dailyClient({ fetchImpl })('leo')).rejects.toMatchObject({ name: 'Error', message, statusCode: 502 })
  })
})

describe('api', () => {
  let behaviour: (sign: string) => Promise<unknown>
  let app: Awaited<ReturnType<typeof buildApp>>

  beforeAll(async () => {
    app = await buildApp({ fetchDaily: async (sign) => (await behaviour(sign)) as never })
    await app.ready()
  })

  it('returns the horoscope and echoes X-Request-Id', async () => {
    behaviour = async (sign) => ({ sign, period: 'daily', date: '2026-11-27', text: 'A busy day ahead.' })
    const r = await app.inject({ url: '/horoscopes/daily?sign=aries', headers: { 'x-request-id': 'abc' } })
    expect(r.statusCode).toBe(200)
    expect(r.headers['x-request-id']).toBe('abc')
    expect(r.json()).toEqual({ sign: 'aries', period: 'daily', date: '2026-11-27', text: 'A busy day ahead.' })
  })

  it.each(SIGNS)('accepts %s', async (sign) => {
    behaviour = async (s) => ({ sign: s, period: 'daily', date: '2026-11-27', text: 't' })
    expect((await app.inject({ url: `/horoscopes/daily?sign=${sign}` })).statusCode).toBe(200)
  })

  it.each([['/horoscopes/daily'], ['/horoscopes/daily?sign='], ['/horoscopes/daily?sign=ophiuchus'], ['/horoscopes/daily?sign=ARIES'], ['/horoscopes/daily?sign=aries&sign=leo']])('422 for %s', async (url) => {
    const r = await app.inject({ url })
    expect(r.statusCode).toBe(422)
    expect(r.json().error).toMatchObject({ code: 'validation_error' })
    expect(r.json().error.request_id).toBeTruthy()
  })

  it('502 upstream_error when the source fails, without leaking details', async () => {
    behaviour = async () => { throw new UpstreamError('horoscope source timed out') }
    const r = await app.inject({ url: '/horoscopes/daily?sign=leo' })
    expect([r.statusCode, r.json().error.code, r.json().error.message]).toEqual([502, 'upstream_error', 'horoscope source timed out'])
  })

  it('an unexpected bug is a 500 with an opaque message', async () => {
    behaviour = async () => { throw new Error('secret internals') }
    const r = await app.inject({ url: '/horoscopes/daily?sign=leo' })
    expect([r.statusCode, r.json().error.message]).toEqual([500, 'internal error'])
  })

  it('404 unknown route, health ok', async () => {
    expect((await app.inject({ url: '/nope' })).json().error.code).toBe('not_found')
    expect((await app.inject({ url: '/health' })).json()).toEqual({ status: 'ok' })
  })

  it('committed OpenAPI snapshot is current', () => {
    const file = new URL('../../../../docs/api/horoscope-adapter.openapi.json', import.meta.url)
    expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(JSON.parse(JSON.stringify(app.swagger())))
  })
})
