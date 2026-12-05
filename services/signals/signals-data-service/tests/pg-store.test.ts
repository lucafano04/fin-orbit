// Runs the real SQL against PostgreSQL in a throwaway schema. Skipped unless TEST_DATABASE_URL is set, e.g.
//   docker run -d --rm --name pgtest -p 54329:5432 -e POSTGRES_PASSWORD=test postgres:16-alpine
//   TEST_DATABASE_URL=postgresql://postgres:test@localhost:54329/postgres npm test
import { randomUUID } from 'node:crypto'
import pg from 'pg'
import { afterAll, beforeAll, describe, expect, it } from 'vitest'
import { pgStore } from '../src/pg-store.ts'
import { migrate } from '../src/schema.ts'
import type { SignalInput } from '../src/types/signal-input.ts'
import type { Store } from '../src/types/store.ts'
import type { TopCompany } from '../src/types/top-company.ts'

const url = process.env.TEST_DATABASE_URL
const input: SignalInput = { ceo_id: 'Q106028933', ceo_name: 'John Ternus', company_name: 'Apple Inc.', sign: 'taurus', horoscope_date: '2026-11-27', score: 0.5287, signal: 'buy' }

describe.skipIf(!url)('pgStore on real PostgreSQL', () => {
  const schema = `test_${randomUUID().replaceAll('-', '')}`
  let admin: pg.Pool
  let pool: pg.Pool
  let store: Store

  beforeAll(async () => {
    admin = new pg.Pool({ connectionString: url })
    await admin.query(`CREATE SCHEMA ${schema}`)
    pool = new pg.Pool({ connectionString: url, options: `-c search_path=${schema}` })
    await migrate(pool)
    await migrate(pool) // idempotent: the service runs it at every start
    store = pgStore(pool)
  })

  afterAll(async () => {
    await pool?.end()
    await admin?.query(`DROP SCHEMA ${schema} CASCADE`)
    await admin?.end()
  })

  it('ping works', async () => {
    await expect(store.ping()).resolves.toBeUndefined()
  })

  it('horoscope: miss, insert, read back, upsert', async () => {
    expect(await store.getHoroscope('aries', '2026-11-27')).toBeNull()
    const first = await store.putHoroscope('aries', '2026-11-27', 'A busy day.')
    expect(first).toMatchObject({ sign: 'aries', date: '2026-11-27', text: 'A busy day.' })
    expect(await store.getHoroscope('aries', '2026-11-27')).toEqual(first)

    const second = await store.putHoroscope('aries', '2026-11-27', 'Changed.')
    expect(second.text).toBe('Changed.')
    expect(new Date(second.fetched_at).getTime()).toBeGreaterThanOrEqual(new Date(first.fetched_at).getTime())
    expect((await pool.query('SELECT count(*)::int AS n FROM horoscopes')).rows[0].n).toBe(1)
  })

  it('dates come back as exact YYYY-MM-DD strings whatever the server/client timezone', async () => {
    for (const day of ['2026-01-01', '2026-03-29', '2026-12-31']) expect((await store.putHoroscope('leo', day, 't')).date).toBe(day)
  })

  it('signal: miss, insert, read back (float preserved), upsert, null ceo_name', async () => {
    expect(await store.getSignal('Q312', '2026-11-27')).toBeNull()
    const first = await store.putSignal('Q312', '2026-11-27', input)
    expect(first).toMatchObject({ company_id: 'Q312', date: '2026-11-27', ...input })
    expect(await store.getSignal('Q312', '2026-11-27')).toEqual(first)

    const second = await store.putSignal('Q312', '2026-11-27', { ...input, signal: 'sell', score: -0.4, ceo_name: null })
    expect(second).toMatchObject({ signal: 'sell', score: -0.4, ceo_name: null })
    expect(await store.getSignal('Q312', '2026-11-28')).toBeNull()
    expect(await store.getSignal('Q2283', '2026-11-27')).toBeNull()
  })

  it('migrate adds company_name to a signals table created without it', async () => {
    await pool.query('ALTER TABLE signals DROP COLUMN company_name')
    await migrate(pool)
    expect((await store.putSignal('Q95', '2026-11-27', input)).company_name).toBe('Apple Inc.')
  })

  it('top ranking: JSONB round trip keeps order, nulls and numbers; upsert replaces the day; one row per day', async () => {
    const entry = (id: string, amount: number, ceo: TopCompany['ceo']): TopCompany => ({ id, name: `Co ${id}`, ceo, market_cap: { amount, currency: 'USD', as_of: '2026-11-30' } })
    const items = [
      entry('Q312', 5177000000000, { id: 'Q1', name: 'John', birth_date: '1975-05-19', birth_date_precision: 'day' }),
      entry('Q790060', 1453000000000.5, { id: 'Q2', name: null, birth_date: null, birth_date_precision: 'year' }),
      entry('Q3', 1, null),
    ]
    expect(await store.getTop('2026-11-30')).toBeNull()
    const first = await store.putTop('2026-11-30', items)
    expect(first.date).toBe('2026-11-30')
    expect(first.items).toEqual(items) // a JS array must reach PostgreSQL as a JSON array, not as a PostgreSQL array
    expect(await store.getTop('2026-11-30')).toEqual(first)

    const second = await store.putTop('2026-11-30', items.slice(0, 1))
    expect(second.items).toHaveLength(1)
    expect(new Date(second.fetched_at).getTime()).toBeGreaterThanOrEqual(new Date(first.fetched_at).getTime())
    expect((await pool.query('SELECT count(*)::int AS n FROM top_companies')).rows[0].n).toBe(1)
    expect(await store.getTop('2026-12-01')).toBeNull()
  })

  it('favourites: per-user lists, ordered by when they were added, upsert keeps added_at, delete is idempotent', async () => {
    const alice = '550e8400-e29b-41d4-a716-446655440000'
    const bob = '6ba7b810-9dad-11d1-80b4-00c04fd430c8'
    expect(await store.listFavourites(alice)).toEqual([])
    const apple = await store.putFavourite(alice, 'Q312', 'Apple Inc.')
    expect(apple).toMatchObject({ company_id: 'Q312', company_name: 'Apple Inc.' })
    expect(new Date(apple.added_at).getTime()).toBeGreaterThan(0)
    await new Promise((r) => setTimeout(r, 10)) // distinct timestamps
    await store.putFavourite(alice, 'Q2283', null)
    await store.putFavourite(bob, 'Q9', 'Someone else')

    expect((await store.listFavourites(alice)).map((f) => f.company_id)).toEqual(['Q312', 'Q2283']) // oldest first
    expect((await store.listFavourites(bob)).map((f) => f.company_id)).toEqual(['Q9']) // never mixed

    const again = await store.putFavourite(alice, 'Q312', 'Apple (renamed)')
    expect(again).toMatchObject({ company_name: 'Apple (renamed)', added_at: apple.added_at }) // original added_at kept
    expect(await store.listFavourites(alice)).toHaveLength(2) // no duplicate

    await store.deleteFavourite(alice, 'Q312')
    await store.deleteFavourite(alice, 'Q312') // second time: no error
    await store.deleteFavourite(alice, 'Q404') // never existed: no error
    expect((await store.listFavourites(alice)).map((f) => f.company_id)).toEqual(['Q2283'])
    expect((await store.listFavourites(bob)).map((f) => f.company_id)).toEqual(['Q9'])
  })

  it('favourites: the database refuses a user id that is not a uuid', async () => {
    await expect(store.putFavourite('not-a-uuid', 'Q1', null)).rejects.toThrow()
  })

  it('the database refuses an empty or non-array ranking', async () => {
    await expect(store.putTop('2026-11-28', [])).rejects.toThrow()
    await expect(pool.query(`INSERT INTO top_companies (day, items) VALUES ('2026-11-28', '{"a":1}')`)).rejects.toThrow()
  })

  it('the database itself rejects values outside the contract', async () => {
    const insert = (sign: string, signal: string, score: number) =>
      pool.query(`INSERT INTO signals (company_id, day, ceo_id, sign, horoscope_date, score, signal) VALUES ('Q9', '2026-11-27', 'Q1', $1, '2026-11-27', $2, $3)`, [sign, score, signal])
    await expect(insert('taurus', 'maybe', 0.1)).rejects.toThrow()
    await expect(insert('ophiuchus', 'buy', 0.1)).rejects.toThrow()
    await expect(insert('taurus', 'buy', 2)).rejects.toThrow()
    await expect(insert('taurus', 'buy', 0.1)).resolves.toBeDefined()
  })
})
