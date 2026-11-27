import type { Pool } from 'pg'
import type { Store } from './types/store.ts'
import type { StoredHoroscope } from './types/stored-horoscope.ts'
import type { StoredSignal } from './types/stored-signal.ts'

type Row = Record<string, unknown>
const iso = (d: unknown) => (d as Date).toISOString()

const HOROSCOPE = 'sign, day::text AS date, text, fetched_at'
const SIGNAL = 'company_id, day::text AS date, ceo_id, ceo_name, sign, horoscope_date::text AS horoscope_date, score, signal, computed_at'

const horoscope = (r: Row) => ({ ...r, fetched_at: iso(r.fetched_at) }) as unknown as StoredHoroscope
const signal = (r: Row) => ({ ...r, computed_at: iso(r.computed_at) }) as unknown as StoredSignal

export function pgStore(pool: Pick<Pool, 'query'>): Store {
  return {
    async ping() {
      await pool.query('SELECT 1')
    },

    async getHoroscope(sign, date) {
      const { rows } = await pool.query(`SELECT ${HOROSCOPE} FROM horoscopes WHERE sign = $1 AND day = $2`, [sign, date])
      return rows[0] ? horoscope(rows[0]) : null
    },

    async putHoroscope(sign, date, text) {
      const { rows } = await pool.query(
        `INSERT INTO horoscopes (sign, day, text) VALUES ($1, $2, $3)
         ON CONFLICT (sign, day) DO UPDATE SET text = EXCLUDED.text, fetched_at = now()
         RETURNING ${HOROSCOPE}`,
        [sign, date, text],
      )
      return horoscope(rows[0])
    },

    async getSignal(companyId, date) {
      const { rows } = await pool.query(`SELECT ${SIGNAL} FROM signals WHERE company_id = $1 AND day = $2`, [companyId, date])
      return rows[0] ? signal(rows[0]) : null
    },

    async putSignal(companyId, date, i) {
      const { rows } = await pool.query(
        `INSERT INTO signals (company_id, day, ceo_id, ceo_name, sign, horoscope_date, score, signal)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
         ON CONFLICT (company_id, day) DO UPDATE SET
           ceo_id = EXCLUDED.ceo_id, ceo_name = EXCLUDED.ceo_name, sign = EXCLUDED.sign,
           horoscope_date = EXCLUDED.horoscope_date, score = EXCLUDED.score, signal = EXCLUDED.signal, computed_at = now()
         RETURNING ${SIGNAL}`,
        [companyId, date, i.ceo_id, i.ceo_name, i.sign, i.horoscope_date, i.score, i.signal],
      )
      return signal(rows[0])
    },
  }
}
