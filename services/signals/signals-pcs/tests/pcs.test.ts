import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { company, fakes, NOW, TODAY, topCompany } from './fakes.ts'

const apple = company('Q312', 'Apple Inc.', '1975-05-19', 'John Ternus') // taurus

async function setup(data: Parameters<typeof fakes>[0] = {}) {
  const f = fakes(data)
  const app = await buildApp({ clients: f.clients, now: () => NOW })
  await app.ready()
  return { ...f, app }
}

describe('GET /signals/:company_id', () => {
  it('cold path: every service in order, then the signal is stored; the second call is served from the cache', async () => {
    const { app, calls } = await setup({ companies: [apple] })
    const first = await app.inject({ url: '/signals/Q312', headers: { 'x-request-id': 'rid-1' } })
    expect(first.statusCode).toBe(200)
    expect(first.headers['x-request-id']).toBe('rid-1')
    expect(first.json()).toMatchObject({
      company_id: 'Q312', date: TODAY, ceo: { id: 'Q3129', name: 'John Ternus' }, sign: 'taurus', horoscope_date: TODAY, score: 0.8, signal: 'buy', cached: false,
    })
    expect(first.json().disclaimer).toMatch(/not financial advice/)
    expect(calls).toEqual([
      `cache.getSignal:Q312/${TODAY}`, 'wikidata.companies:Q312', `cache.getHoroscope:taurus/${TODAY}`, 'horoscopes.daily:taurus',
      `cache.putHoroscope:taurus/${TODAY}`, 'sentiment.analyze', `cache.putSignal:Q312/${TODAY}`,
    ])

    calls.length = 0
    const second = await app.inject({ url: '/signals/Q312' })
    expect(second.json()).toMatchObject({ company_id: 'Q312', signal: 'buy', sign: 'taurus', cached: true })
    expect(calls).toEqual([`cache.getSignal:Q312/${TODAY}`]) // nothing else is touched
  })

  it('a cached horoscope of the sign spares the source call', async () => {
    const { app, calls, horoscopes } = await setup({ companies: [apple] })
    horoscopes.set(`taurus/${TODAY}`, { sign: 'taurus', date: TODAY, text: 'Terrible losses ahead.', fetched_at: NOW.toISOString() })
    const r = await app.inject({ url: '/signals/Q312' })
    expect([r.statusCode, r.json().signal, r.json().score]).toEqual([200, 'hold', 0.45]) // computed from the cached text, not "Great ..."
    expect(calls).not.toContain('horoscopes.daily:taurus')
    expect(calls).not.toContain(`cache.putHoroscope:taurus/${TODAY}`)
  })

  it('every downstream call carries the request id', async () => {
    const { app, reqIds } = await setup({ companies: [apple] })
    await app.inject({ url: '/signals/Q312', headers: { 'x-request-id': 'trace-me' } })
    expect([...reqIds]).toEqual(['trace-me'])
  })

  it('404 not_found when Wikidata does not know a business with that id', async () => {
    const { app } = await setup({ companies: [] })
    const r = await app.inject({ url: '/signals/Q5' })
    expect([r.statusCode, r.json().error.code]).toEqual([404, 'not_found'])
  })

  it.each([
    ['no CEO', { ...apple, ceo: null }, 'ceo_not_found'],
    ['a CEO without exact birth date', company('Q312', 'Apple Inc.', null), 'birth_date_unknown'],
  ])('422 for %s, and nothing is cached or asked of the horoscope source', async (_n, c, code) => {
    const { app, calls } = await setup({ companies: [c] })
    const r = await app.inject({ url: '/signals/Q312' })
    expect([r.statusCode, r.json().error.code]).toEqual([422, code])
    expect(calls.filter((x) => x.startsWith('horoscopes.') || x.startsWith('cache.put') || x.startsWith('sentiment'))).toEqual([])
  })

  it('a horoscope dated another day is returned but not stored as today signal', async () => {
    const { app, calls, signals } = await setup({ companies: [apple], horoscopeDate: '2026-11-29' })
    const r = await app.inject({ url: '/signals/Q312' })
    expect([r.statusCode, r.json().horoscope_date, r.json().date, r.json().cached]).toEqual([200, '2026-11-29', TODAY, false])
    expect(calls).not.toContain(`cache.putSignal:Q312/${TODAY}`)
    expect(signals.size).toBe(0)
  })

  it('the cache is optional: with signals-data-service down the signal is still computed', async () => {
    const { app, state } = await setup({ companies: [apple] })
    state.cacheDown = true
    const r = await app.inject({ url: '/signals/Q312' })
    expect([r.statusCode, r.json().signal, r.json().cached]).toEqual([200, 'buy', false])
  })

  it('after the first cache failure the cache is not tried again in the same request (each try can cost a timeout)', async () => {
    const { app, state, calls } = await setup({ companies: [apple] })
    state.cacheDown = true
    await app.inject({ url: '/signals/Q312' })
    expect(calls.filter((c) => c.startsWith('cache.'))).toEqual([`cache.getSignal:Q312/${TODAY}`])
    calls.length = 0
    await app.inject({ url: '/signals/Q312' }) // a new request tries the cache again (it may be back)
    expect(calls.filter((c) => c.startsWith('cache.'))).toHaveLength(1)
  })

  it.each([
    ['wikidata-adapter', 'wikidataDown'],
    ['horoscope-adapter', 'horoscopeDown'],
    ['sentiment-service', 'sentimentDown'],
  ] as const)('502 upstream_error naming %s when it is down', async (service, flag) => {
    const { app, state } = await setup({ companies: [apple] })
    state[flag] = true
    const r = await app.inject({ url: '/signals/Q312' })
    expect([r.statusCode, r.json().error.code, r.json().error.message]).toEqual([502, 'upstream_error', `${service} unreachable`])
  })

  it.each([['/signals/312'], ['/signals/q312'], ['/signals/Q0'], ['/signals/Q312;DROP']])('422 validation_error for %s', async (url) => {
    const { app, calls } = await setup()
    const r = await app.inject({ url })
    expect([r.statusCode, r.json().error.code]).toEqual([422, 'validation_error'])
    expect(calls).toEqual([])
  })
})

describe('GET /signals/top', () => {
  const candidates = [
    topCompany('Q1', 'Alpha'), // taurus
    topCompany('Q2', 'Beta', null), // no exact birth date -> skipped
    topCompany('Q3', 'Gamma'), // taurus again: shares the horoscope with Alpha
    topCompany('Q4', 'Delta', '1971-06-28'), // cancer
    topCompany('Q5', 'Epsilon'),
  ]

  it('takes the first `limit` companies with a sign, reports the skipped ones, keeps the ranking order', async () => {
    const { app, calls } = await setup({ top: candidates })
    const r = await app.inject({ url: '/signals/top?limit=2' })
    const body = r.json()
    expect(r.statusCode).toBe(200)
    expect(body.date).toBe(TODAY)
    expect(body.items.map((i: { company_id: string }) => i.company_id)).toEqual(['Q1', 'Q3'])
    expect(body.items[0]).toMatchObject({ company_name: 'Alpha', market_cap: { amount: 1e12, currency: 'USD' }, sign: 'taurus', signal: 'buy', cached: false })
    expect(body.skipped).toEqual([{ company_id: 'Q2', company_name: 'Beta', reason: 'birth_date_unknown' }])
    expect(calls).toContain('wikidata.top:9') // limit * 2 + 5 candidates, so skips do not leave the list short
    expect(calls.filter((c) => c === 'horoscopes.daily:taurus')).toHaveLength(1) // Alpha and Gamma share one source call
    expect(calls).not.toContain('cache.getSignal:Q4/' + TODAY) // companies beyond the limit are not touched
  })

  it('serves cached signals and computes only the others', async () => {
    const { app, calls, signals } = await setup({ top: candidates })
    await app.inject({ url: '/signals/top?limit=2' })
    signals.delete(`Q3/${TODAY}`)
    calls.length = 0
    const r = await app.inject({ url: '/signals/top?limit=2' })
    expect(r.json().items.map((i: { company_id: string; cached: boolean }) => [i.company_id, i.cached])).toEqual([['Q1', true], ['Q3', false]])
    expect(calls.filter((c) => c.startsWith('sentiment'))).toHaveLength(1)
  })

  it('returns fewer items when there are not enough candidates; CEOs missing altogether are skipped too', async () => {
    const { app } = await setup({ top: [topCompany('Q1', 'Alpha'), { ...topCompany('Q2', 'Beta'), ceo: null }] })
    const r = await app.inject({ url: '/signals/top?limit=10' })
    expect(r.json().items).toHaveLength(1)
    expect(r.json().skipped).toEqual([{ company_id: 'Q2', company_name: 'Beta', reason: 'ceo_not_found' }])
  })

  it('defaults to 10 and 502s when Wikidata is down', async () => {
    const { app, calls, state } = await setup({ top: candidates })
    await app.inject({ url: '/signals/top' })
    expect(calls).toContain('wikidata.top:25') // 10 * 2 + 5
    state.wikidataDown = true
    const r = await app.inject({ url: '/signals/top' })
    expect([r.statusCode, r.json().error.message]).toEqual([502, 'wikidata-adapter unreachable'])
  })

  it.each([['limit=0'], ['limit=26'], ['limit=x'], ['limit=1.5']])('422 for %s', async (qs) => {
    const { app } = await setup({ top: candidates })
    expect((await app.inject({ url: `/signals/top?${qs}` })).statusCode).toBe(422)
  })
})

describe('platform', () => {
  it('health, unknown route, OpenAPI snapshot', async () => {
    const { app } = await setup()
    expect((await app.inject({ url: '/health' })).json()).toEqual({ status: 'ok' })
    expect((await app.inject({ url: '/nope' })).json().error.code).toBe('not_found')
    const file = new URL('../../../../docs/api/signals-pcs.openapi.json', import.meta.url)
    expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(JSON.parse(JSON.stringify(app.swagger())))
  })
})
