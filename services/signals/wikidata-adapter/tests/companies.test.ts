import { readFileSync } from 'node:fs'
import { beforeAll, describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { buildQuery, buildTopQuery, pickCeo, pickMarketCaps, toCompanies, UpstreamError } from '../src/wikidata.ts'
import type { Binding } from '../src/types/binding.ts'

const E = 'http://www.wikidata.org/entity/'
const cell = (value: string) => ({ value })

// A row as returned by the SPARQL query (statements with an end time are already filtered out by the query).
function row(c: string, cLabel: string, ceo?: { id: string; label?: string; rank?: 'Normal' | 'Preferred'; start?: string; dob?: string; prec?: number }): Binding {
  const b: Binding = { c: cell(E + c), cLabel: cell(cLabel) }
  if (!ceo) return b
  b.ceo = cell(E + ceo.id)
  b.ceoLabel = cell(ceo.label ?? ceo.id) // the label service falls back to the QID when there is no label
  b.rank = cell(`http://wikiba.se/ontology#${ceo.rank ?? 'Normal'}Rank`)
  if (ceo.start) b.start = cell(ceo.start)
  if (ceo.dob) b.dob = cell(ceo.dob)
  if (ceo.prec) b.prec = cell(String(ceo.prec))
  return b
}

describe('pickCeo', () => {
  it('preferred rank wins over a later normal statement (Nvidia: interim CEO then Jensen Huang)', () => {
    const ceo = pickCeo([
      row('Q182477', 'Nvidia', { id: 'Q124912278', label: 'Colette Kress', start: '2026-11-12T00:00:00Z', dob: '1967-01-01T00:00:00Z', prec: 9 }),
      row('Q182477', 'Nvidia', { id: 'Q305177', label: 'Jensen Huang', rank: 'Preferred', start: '2026-11-01T00:00:00Z', dob: '1963-02-17T00:00:00Z', prec: 11 }),
    ])
    expect(ceo).toEqual({ id: 'Q305177', name: 'Jensen Huang', birth_date: '1963-02-17', birth_date_precision: 'day' })
  })

  it('without a preferred rank, the latest start wins', () => {
    const ceo = pickCeo([
      row('Q1', 'Co', { id: 'Q10', label: 'Old', start: '2010-01-01T00:00:00Z', dob: '1950-01-01T00:00:00Z', prec: 11 }),
      row('Q1', 'Co', { id: 'Q11', label: 'New', start: '2020-01-01T00:00:00Z', dob: '1960-05-05T00:00:00Z', prec: 11 }),
      row('Q1', 'Co', { id: 'Q12', label: 'No start', dob: '1970-01-01T00:00:00Z', prec: 11 }),
    ])
    expect(ceo?.id).toBe('Q11')
  })

  it('a CEO without any label has name null (Apple)', () => {
    expect(pickCeo([row('Q312', 'Apple Inc.', { id: 'Q106028933', dob: '1975-05-19T00:00:00Z', prec: 11 })])).toEqual({
      id: 'Q106028933', name: null, birth_date: '1975-05-19', birth_date_precision: 'day',
    })
  })

  it('year-only dates are not a birth date', () => {
    expect(pickCeo([row('Q1', 'Co', { id: 'Q10', label: 'X', dob: '1966-01-01T00:00:00Z', prec: 9 })])).toMatchObject({ birth_date: null, birth_date_precision: 'year' })
  })

  it('duplicate identical dates are fine, conflicting exact dates are ambiguous', () => {
    const same = pickCeo([row('Q1', 'Co', { id: 'Q10', dob: '1960-11-01T00:00:00Z', prec: 11 }), row('Q1', 'Co', { id: 'Q10', dob: '1960-11-01T00:00:00Z', prec: 11 })])
    expect(same?.birth_date).toBe('1960-11-01')
    const conflict = pickCeo([row('Q1', 'Co', { id: 'Q10', dob: '1960-11-01T00:00:00Z', prec: 11 }), row('Q1', 'Co', { id: 'Q10', dob: '1960-11-02T00:00:00Z', prec: 11 })])
    expect(conflict?.birth_date).toBeNull()
  })

  it('a more precise date beats a vaguer one', () => {
    const ceo = pickCeo([row('Q1', 'Co', { id: 'Q10', dob: '1960-01-01T00:00:00Z', prec: 9 }), row('Q1', 'Co', { id: 'Q10', dob: '1960-11-01T00:00:00Z', prec: 11 })])
    expect(ceo).toMatchObject({ birth_date: '1960-11-01', birth_date_precision: 'day' })
  })

  it('no CEO -> null', () => {
    expect(pickCeo([row('Q1', 'Co')])).toBeNull()
  })

  it('a CEO without any birth date -> nulls', () => {
    expect(pickCeo([row('Q1', 'Co', { id: 'Q10', label: 'X' })])).toMatchObject({ birth_date: null, birth_date_precision: null })
  })
})

describe('toCompanies / buildQuery', () => {
  it('keeps the requested order and omits unknown ids', () => {
    const rows = [row('Q2', 'Two'), row('Q1', 'One', { id: 'Q10', label: 'Boss', dob: '1960-01-02T00:00:00Z', prec: 11 })]
    expect(toCompanies(rows, ['Q1', 'Q404', 'Q2']).map((c) => c.id)).toEqual(['Q1', 'Q2'])
  })

  it('only interpolates valid QIDs', () => {
    expect(buildQuery(['Q312', 'Q2283'])).toContain('VALUES ?c { wd:Q312 wd:Q2283 }')
    for (const bad of [['Q1} UNION {'], ['q1'], ['Q0'], []]) expect(() => buildQuery(bad)).toThrow()
  })
})

// A market-cap row as returned by the top query.
const cap = (c: string, amount: number, when: string, rank: 'Normal' | 'Preferred' = 'Normal'): Binding => ({
  c: cell(E + c), amount: cell(String(amount)), when: cell(`${when}T00:00:00Z`), rank: cell(`http://wikiba.se/ontology#${rank}Rank`),
})

describe('pickMarketCaps / buildTopQuery', () => {
  it('a preferred statement wins over a more recent normal one (Nvidia), else the most recent; biggest first', () => {
    const caps = pickMarketCaps([
      cap('Q182477', 3932e9, '2026-11-14'), cap('Q182477', 3031e9, '2026-11-10', 'Preferred'),
      cap('Q312', 4000e9, '2026-10-01'), cap('Q312', 5177e9, '2026-11-14'),
      cap('Q2283', 3890e9, '2026-11-14'),
    ])
    expect(caps.map((c) => [c.id, c.amount, c.as_of])).toEqual([['Q312', 5177e9, '2026-11-14'], ['Q2283', 3890e9, '2026-11-14'], ['Q182477', 3031e9, '2026-11-10']])
    expect(caps[0].currency).toBe('USD')
  })

  it('ignores rows without amount or date', () => {
    expect(pickMarketCaps([{ c: cell(E + 'Q1') }, { c: cell(E + 'Q2'), amount: cell('1e12') }, cap('Q3', NaN, '2026-01-01')])).toEqual([])
  })

  it('builds the query from a Date: current members only, USD, dated, not deprecated', () => {
    const q = buildTopQuery(new Date('2025-11-27T15:00:00Z'))
    expect(q).toContain('"2025-11-27T00:00:00Z"^^xsd:dateTime')
    for (const part of ['wd:Q242345', 'wd:Q4917', 'pq:P585', 'DeprecatedRank', 'FILTER NOT EXISTS { ?m pq:P582 ?mEnd }']) expect(q).toContain(part)
  })
})

describe('api /companies/top', () => {
  const queries: string[] = []
  let app: Awaited<ReturnType<typeof buildApp>>
  const apple = row('Q312', 'Apple Inc.', { id: 'Q106028933', label: 'John Ternus', dob: '1975-05-19T00:00:00Z', prec: 11 })
  const msft = row('Q2283', 'Microsoft', { id: 'Q7426870', label: 'Satya Nadella', dob: '1967-08-19T00:00:00Z', prec: 11 })
  let capRows: Binding[]

  beforeAll(async () => {
    app = await buildApp({
      now: () => new Date('2026-11-27T10:00:00Z'),
      runQuery: async (q) => (queries.push(q), q.includes('P2226') ? capRows : [msft, apple]), // company rows deliberately out of order
    })
    await app.ready()
  })

  it('ranks by market cap, adds market_cap, keeps the ranking order and asks only for fresh data', async () => {
    capRows = [cap('Q2283', 3890e9, '2026-11-14'), cap('Q312', 5177e9, '2026-11-14'), cap('Q739084', 1587e9, '2021-07-17')]
    const r = await app.inject({ url: '/companies/top?limit=2&max_age_days=30' })
    expect(r.statusCode).toBe(200)
    expect(r.json().items.map((c: { id: string; market_cap: { amount: number } }) => [c.id, c.market_cap.amount])).toEqual([['Q312', 5177e9], ['Q2283', 3890e9]])
    expect(r.json().items[0]).toEqual({
      id: 'Q312', name: 'Apple Inc.', ceo: { id: 'Q106028933', name: 'John Ternus', birth_date: '1975-05-19', birth_date_precision: 'day' },
      market_cap: { amount: 5177e9, currency: 'USD', as_of: '2026-11-14' },
    })
    expect(queries.at(-2)).toContain('"2026-10-28T00:00:00Z"^^xsd:dateTime') // 30 days before the injected now
    expect(queries.at(-1)).toContain('VALUES ?c { wd:Q312 wd:Q2283 }')
  })

  it('defaults to 10 items / 365 days', async () => {
    capRows = Array.from({ length: 12 }, (_, i) => cap(`Q${100 + i}`, (50 - i) * 1e9, '2026-11-01'))
    await app.inject({ url: '/companies/top' })
    expect(queries.at(-1)!.match(/wd:Q\d+/g)).toHaveLength(10 + 1) // 10 ids + the Q4830453 business class
    expect(queries.at(-2)).toContain('"2025-11-27T00:00:00Z"^^xsd:dateTime')
  })

  it('no fresh data -> empty list, no second query', async () => {
    capRows = []
    const before = queries.length
    expect((await app.inject({ url: '/companies/top' })).json()).toEqual({ items: [] })
    expect(queries.length - before).toBe(1)
  })

  it.each([['limit=0'], ['limit=51'], ['limit=x'], ['max_age_days=0'], ['max_age_days=99999']])('422 for %s', async (qs) => {
    expect((await app.inject({ url: `/companies/top?${qs}` })).statusCode).toBe(422)
  })
})

describe('api', () => {
  const queries: string[] = []
  let behaviour: () => Promise<Binding[]>
  let app: Awaited<ReturnType<typeof buildApp>>

  beforeAll(async () => {
    app = await buildApp({ runQuery: async (q) => (queries.push(q), behaviour()) })
    await app.ready()
  })

  it('returns normalised companies, de-duplicates ids and echoes X-Request-Id', async () => {
    behaviour = async () => [row('Q312', 'Apple Inc.', { id: 'Q265852', label: 'Tim Cook', dob: '1960-11-01T00:00:00Z', prec: 11 })]
    const r = await app.inject({ url: '/companies?ids=Q312,Q312', headers: { 'x-request-id': 'abc' } })
    expect(r.statusCode).toBe(200)
    expect(r.headers['x-request-id']).toBe('abc')
    expect(r.json()).toEqual({ items: [{ id: 'Q312', name: 'Apple Inc.', ceo: { id: 'Q265852', name: 'Tim Cook', birth_date: '1960-11-01', birth_date_precision: 'day' } }] })
    expect(queries.at(-1)).toContain('VALUES ?c { wd:Q312 }')
  })

  it('serialises a company without CEO as ceo: null', async () => {
    behaviour = async () => [row('Q1', 'One')]
    expect((await app.inject({ url: '/companies?ids=Q1' })).json()).toEqual({ items: [{ id: 'Q1', name: 'One', ceo: null }] })
  })

  it.each([['/companies'], ['/companies?ids='], ['/companies?ids=Q1;DROP'], ['/companies?ids=q312'], [`/companies?ids=${Array.from({ length: 26 }, (_, i) => `Q${i + 1}`).join(',')}`]])('422 for %s', async (url) => {
    const r = await app.inject({ url })
    expect(r.statusCode).toBe(422)
    expect(r.json().error).toMatchObject({ code: 'validation_error' })
  })

  it('502 upstream_error when Wikidata fails, without leaking details', async () => {
    behaviour = async () => { throw new UpstreamError('wikidata timed out') }
    const r = await app.inject({ url: '/companies?ids=Q312' })
    expect([r.statusCode, r.json().error.code, r.json().error.message]).toEqual([502, 'upstream_error', 'wikidata timed out'])
  })

  it('an unexpected bug is a 500 with an opaque message', async () => {
    behaviour = async () => { throw new Error('secret internals') }
    const r = await app.inject({ url: '/companies?ids=Q312' })
    expect([r.statusCode, r.json().error.message]).toEqual([500, 'internal error'])
  })

  it('404 unknown route, health ok', async () => {
    expect((await app.inject({ url: '/nope' })).json().error.code).toBe('not_found')
    expect((await app.inject({ url: '/health' })).json()).toEqual({ status: 'ok' })
  })

  it('committed OpenAPI snapshot is current', () => {
    const file = new URL('../../../../docs/api/wikidata-adapter.openapi.json', import.meta.url)
    expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(JSON.parse(JSON.stringify(app.swagger())))
  })
})
