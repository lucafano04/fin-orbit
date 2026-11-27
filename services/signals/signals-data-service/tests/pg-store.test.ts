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

const url = process.env.TEST_DATABASE_URL
const input: SignalInput = { ceo_id: 'Q106028933', ceo_name: 'John Ternus', sign: 'taurus', horoscope_date: '2026-11-27', score: 0.5287, signal: 'buy' }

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

  it('the database itself rejects values outside the contract', async () => {
    const insert = (sign: string, signal: string, score: number) =>
      pool.query(`INSERT INTO signals (company_id, day, ceo_id, sign, horoscope_date, score, signal) VALUES ('Q9', '2026-11-27', 'Q1', $1, '2026-11-27', $2, $3)`, [sign, score, signal])
    await expect(insert('taurus', 'maybe', 0.1)).rejects.toThrow()
    await expect(insert('ophiuchus', 'buy', 0.1)).rejects.toThrow()
    await expect(insert('taurus', 'buy', 2)).rejects.toThrow()
    await expect(insert('taurus', 'buy', 0.1)).resolves.toBeDefined()
  })
})
