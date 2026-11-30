import { readFileSync } from 'node:fs'
import { beforeAll, describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { SIGNS } from '../src/signs.ts'
import { memoryStore } from './memory-store.ts'

const signalBody = { ceo_id: 'Q106028933', ceo_name: 'John Ternus', sign: 'taurus', horoscope_date: '2026-11-27', score: 0.5287, signal: 'buy' }
const json = { 'content-type': 'application/json' }

describe('api', () => {
  const store = memoryStore()
  let app: Awaited<ReturnType<typeof buildApp>>
  beforeAll(async () => {
    app = await buildApp({ store })
    await app.ready()
  })

  describe('horoscope cache', () => {
    it('is a 404 on a miss, then a round trip after PUT', async () => {
      const miss = await app.inject({ url: '/horoscopes/aries/2026-11-27' })
      expect([miss.statusCode, miss.json().error.code]).toEqual([404, 'not_found'])

      const put = await app.inject({ method: 'PUT', url: '/horoscopes/aries/2026-11-27', headers: { ...json, 'x-request-id': 'abc' }, payload: { text: 'A busy day.' } })
      expect(put.statusCode).toBe(200)
      expect(put.headers['x-request-id']).toBe('abc')
      expect(put.json()).toMatchObject({ sign: 'aries', date: '2026-11-27', text: 'A busy day.' })

      const hit = await app.inject({ url: '/horoscopes/aries/2026-11-27' })
      expect(hit.json()).toEqual(put.json())
    })

    it('PUT overwrites (idempotent upsert) and other days/signs are separate entries', async () => {
      await app.inject({ method: 'PUT', url: '/horoscopes/leo/2026-11-27', headers: json, payload: { text: 'first' } })
      await app.inject({ method: 'PUT', url: '/horoscopes/leo/2026-11-27', headers: json, payload: { text: 'second' } })
      expect((await app.inject({ url: '/horoscopes/leo/2026-11-27' })).json().text).toBe('second')
      expect((await app.inject({ url: '/horoscopes/leo/2026-11-28' })).statusCode).toBe(404)
      expect((await app.inject({ url: '/horoscopes/virgo/2026-11-27' })).statusCode).toBe(404)
    })

    it.each(SIGNS)('accepts %s', async (sign) => {
      expect((await app.inject({ method: 'PUT', url: `/horoscopes/${sign}/2026-11-27`, headers: json, payload: { text: 't' } })).statusCode).toBe(200)
    })

    it.each([
      ['unknown sign', 'PUT', '/horoscopes/ophiuchus/2026-11-27', { text: 't' }],
      ['uppercase sign', 'GET', '/horoscopes/ARIES/2026-11-27', undefined],
      ['impossible date', 'GET', '/horoscopes/aries/2026-13-45', undefined],
      ['malformed date', 'GET', '/horoscopes/aries/27-11-2026', undefined],
      ['empty text', 'PUT', '/horoscopes/aries/2026-11-27', { text: '' }],
      ['blank text', 'PUT', '/horoscopes/aries/2026-11-27', { text: '   ' }],
      ['missing text', 'PUT', '/horoscopes/aries/2026-11-27', {}],
      ['non-string text', 'PUT', '/horoscopes/aries/2026-11-27', { text: { a: 1 } }],
    ])('422 for %s', async (_name, method, url, payload) => {
      const r = await app.inject({ method: method as 'GET' | 'PUT', url, headers: json, payload })
      expect(r.statusCode).toBe(422)
      expect(r.json().error).toMatchObject({ code: 'validation_error' })
      expect(r.json().error.request_id).toBeTruthy()
    })
  })

  describe('signal cache', () => {
    it('is a 404 on a miss, then a round trip after PUT', async () => {
      expect((await app.inject({ url: '/signals/Q312/2026-11-27' })).statusCode).toBe(404)
      const put = await app.inject({ method: 'PUT', url: '/signals/Q312/2026-11-27', headers: json, payload: signalBody })
      expect(put.statusCode).toBe(200)
      expect(put.json()).toMatchObject({ company_id: 'Q312', date: '2026-11-27', ...signalBody })
      expect((await app.inject({ url: '/signals/Q312/2026-11-27' })).json()).toEqual(put.json())
    })

    it('ceo_name is optional and stored as null', async () => {
      const { ceo_name, ...withoutName } = signalBody
      const r = await app.inject({ method: 'PUT', url: '/signals/Q2283/2026-11-27', headers: json, payload: withoutName })
      expect([r.statusCode, r.json().ceo_name]).toEqual([200, null])
    })

    it('PUT overwrites the day of a company only', async () => {
      await app.inject({ method: 'PUT', url: '/signals/Q380/2026-11-27', headers: json, payload: signalBody })
      await app.inject({ method: 'PUT', url: '/signals/Q380/2026-11-27', headers: json, payload: { ...signalBody, signal: 'sell', score: -0.5 } })
      expect((await app.inject({ url: '/signals/Q380/2026-11-27' })).json()).toMatchObject({ signal: 'sell', score: -0.5 })
      expect((await app.inject({ url: '/signals/Q380/2026-11-28' })).statusCode).toBe(404)
    })

    it.each([
      ['bad company id', '/signals/312/2026-11-27', signalBody],
      ['bad date', '/signals/Q312/2026-02-30', signalBody],
      ['score above 1', '/signals/Q312/2026-11-27', { ...signalBody, score: 1.5 }],
      ['score below -1', '/signals/Q312/2026-11-27', { ...signalBody, score: -1.01 }],
      ['unknown signal', '/signals/Q312/2026-11-27', { ...signalBody, signal: 'maybe' }],
      ['unknown sign', '/signals/Q312/2026-11-27', { ...signalBody, sign: 'ophiuchus' }],
      ['bad ceo id', '/signals/Q312/2026-11-27', { ...signalBody, ceo_id: 'john' }],
      ['bad horoscope_date', '/signals/Q312/2026-11-27', { ...signalBody, horoscope_date: 'today' }],
      ['missing score', '/signals/Q312/2026-11-27', { ...signalBody, score: undefined }],
    ])('422 for %s', async (_name, url, payload) => {
      const r = await app.inject({ method: 'PUT', url, headers: json, payload })
      expect([r.statusCode, r.json().error.code]).toEqual([422, 'validation_error'])
    })
  })

  describe('top ranking cache', () => {
    const item = (id: string, name: string, amount: number, birth: string | null = '1975-05-19') => ({
      id, name,
      ceo: { id: `${id}9`, name: 'A CEO', birth_date: birth, birth_date_precision: birth ? 'day' : 'year' },
      market_cap: { amount, currency: 'USD', as_of: '2026-11-30' },
    })
    const items = [item('Q312', 'Apple Inc.', 5177e9), item('Q2283', 'Microsoft', 3890e9, null), { ...item('Q790060', 'Broadcom', 1453e9), ceo: null }]

    it('is a 404 on a miss, then a round trip that keeps the order and nulls', async () => {
      expect((await app.inject({ url: '/top-companies/2026-11-30' })).statusCode).toBe(404)
      const put = await app.inject({ method: 'PUT', url: '/top-companies/2026-11-30', headers: json, payload: { items } })
      expect(put.statusCode).toBe(200)
      expect(put.json()).toMatchObject({ date: '2026-11-30', items })
      expect((await app.inject({ url: '/top-companies/2026-11-30' })).json()).toEqual(put.json())
      expect((await app.inject({ url: '/top-companies/2026-12-01' })).statusCode).toBe(404) // one entry per day
    })

    it('PUT overwrites the day', async () => {
      await app.inject({ method: 'PUT', url: '/top-companies/2026-11-29', headers: json, payload: { items } })
      await app.inject({ method: 'PUT', url: '/top-companies/2026-11-29', headers: json, payload: { items: items.slice(0, 1) } })
      expect((await app.inject({ url: '/top-companies/2026-11-29' })).json().items).toHaveLength(1)
    })

    it.each([
      ['an empty ranking', { items: [] }],
      ['no items', {}],
      ['more than 50 items', { items: Array.from({ length: 51 }, (_, i) => item(`Q${i + 1}`, 'X', 1)) }],
      ['a bad company id', { items: [item('312', 'X', 1)] }],
      ['a negative market cap', { items: [item('Q1', 'X', -5)] }],
      ['a non-USD market cap', { items: [{ ...item('Q1', 'X', 1), market_cap: { amount: 1, currency: 'EUR', as_of: '2026-11-30' } }] }],
      ['a missing market cap', { items: [{ id: 'Q1', name: 'X', ceo: null }] }],
      ['an impossible CEO birth date', { items: [item('Q1', 'X', 1, '2026-02-30')] }],
    ])('422 for %s', async (_name, payload) => {
      const r = await app.inject({ method: 'PUT', url: '/top-companies/2026-11-30', headers: json, payload })
      expect([r.statusCode, r.json().error.code]).toEqual([422, 'validation_error'])
    })

    it('422 for an impossible date', async () => {
      expect((await app.inject({ url: '/top-companies/2026-13-01' })).statusCode).toBe(422)
    })
  })

  describe('platform', () => {
    it('health follows the database', async () => {
      expect((await app.inject({ url: '/health' })).json()).toEqual({ status: 'ok' })
      store.down = true
      const r = await app.inject({ url: '/health' })
      store.down = false
      expect([r.statusCode, r.json()]).toEqual([503, { status: 'unavailable' }])
    })

    it('a store failure is a 500 with an opaque message', async () => {
      const broken = await buildApp({ store: { ...store, getHoroscope: async () => { throw new Error('secret internals') } } })
      const r = await broken.inject({ url: '/horoscopes/aries/2026-11-27' })
      expect([r.statusCode, r.json().error.code, r.json().error.message]).toEqual([500, 'internal_error', 'internal error'])
    })

    it('400 on malformed JSON, 404 on unknown route', async () => {
      const bad = await app.inject({ method: 'PUT', url: '/horoscopes/aries/2026-11-27', headers: json, payload: '{nope' })
      expect([bad.statusCode, bad.json().error.code]).toEqual([400, 'bad_request'])
      expect((await app.inject({ url: '/nope' })).json().error.code).toBe('not_found')
    })

    it('committed OpenAPI snapshot is current', () => {
      const file = new URL('../../../../docs/api/signals-data-service.openapi.json', import.meta.url)
      expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(JSON.parse(JSON.stringify(app.swagger())))
    })
  })
})
