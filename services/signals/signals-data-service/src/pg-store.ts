import type { Pool } from 'pg'
import type { Favourite } from './types/favourite.ts'
import type { Store } from './types/store.ts'
import type { StoredHoroscope } from './types/stored-horoscope.ts'
import type { StoredSignal } from './types/stored-signal.ts'
import type { StoredTop } from './types/stored-top.ts'

type Row = Record<string, unknown>
const iso = (d: unknown) => (d as Date).toISOString()

const HOROSCOPE = 'sign, day::text AS date, text, fetched_at'
const SIGNAL = 'company_id, day::text AS date, ceo_id, ceo_name, company_name, sign, horoscope_date::text AS horoscope_date, score, signal, computed_at'

const TOP = 'day::text AS date, items, fetched_at'
const FAVOURITE = 'company_id, company_name, added_at'

const favourite = (r: Row) => ({ ...r, added_at: iso(r.added_at) }) as unknown as Favourite

const top = (r: Row) => ({ ...r, fetched_at: iso(r.fetched_at) }) as unknown as StoredTop // pg parses JSONB into objects by itself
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
        `INSERT INTO signals (company_id, day, ceo_id, ceo_name, sign, horoscope_date, score, signal, company_name)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
         ON CONFLICT (company_id, day) DO UPDATE SET
           ceo_id = EXCLUDED.ceo_id, ceo_name = EXCLUDED.ceo_name, company_name = EXCLUDED.company_name, sign = EXCLUDED.sign,
           horoscope_date = EXCLUDED.horoscope_date, score = EXCLUDED.score, signal = EXCLUDED.signal, computed_at = now()
         RETURNING ${SIGNAL}`,
        [companyId, date, i.ceo_id, i.ceo_name, i.sign, i.horoscope_date, i.score, i.signal, i.company_name],
      )
      return signal(rows[0])
    },

    async getTop(date) {
      const { rows } = await pool.query(`SELECT ${TOP} FROM top_companies WHERE day = $1`, [date])
      return rows[0] ? top(rows[0]) : null
    },

    async putTop(date, items) {
      const { rows } = await pool.query(
        `INSERT INTO top_companies (day, items) VALUES ($1, $2::jsonb)
         ON CONFLICT (day) DO UPDATE SET items = EXCLUDED.items, fetched_at = now()
         RETURNING ${TOP}`,
        [date, JSON.stringify(items)], // an array must be sent as JSON text: pg would turn a JS array into a PostgreSQL array
      )
      return top(rows[0])
    },

    async listFavourites(userId) {
      const { rows } = await pool.query(`SELECT ${FAVOURITE} FROM favourites WHERE user_id = $1 ORDER BY added_at, company_id`, [userId])
      return rows.map(favourite)
    },

    async putFavourite(userId, companyId, companyName) {
      const { rows } = await pool.query(
        `INSERT INTO favourites (user_id, company_id, company_name) VALUES ($1, $2, $3)
         ON CONFLICT (user_id, company_id) DO UPDATE SET company_name = EXCLUDED.company_name
         RETURNING ${FAVOURITE}`,
        [userId, companyId, companyName],
      )
      return favourite(rows[0])
    },

    async deleteFavourite(userId, companyId) {
      await pool.query('DELETE FROM favourites WHERE user_id = $1 AND company_id = $2', [userId, companyId])
    },
  }
}
