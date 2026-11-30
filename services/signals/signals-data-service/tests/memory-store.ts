import type { Store } from '../src/types/store.ts'
import type { StoredHoroscope } from '../src/types/stored-horoscope.ts'
import type { StoredSignal } from '../src/types/stored-signal.ts'

// In-memory Store with the same semantics as pgStore (upserts, null on miss) for API tests without a database.
export function memoryStore(): Store & { down: boolean } {
  const horoscopes = new Map<string, StoredHoroscope>()
  const signals = new Map<string, StoredSignal>()
  const store = {
    down: false,
    async ping() {
      if (store.down) throw new Error('db down')
    },
    async getHoroscope(sign, date) {
      return horoscopes.get(`${sign}/${date}`) ?? null
    },
    async putHoroscope(sign, date, text) {
      const row = { sign, date, text, fetched_at: new Date().toISOString() }
      horoscopes.set(`${sign}/${date}`, row)
      return row
    },
    async getSignal(companyId, date) {
      return signals.get(`${companyId}/${date}`) ?? null
    },
    async putSignal(companyId, date, input) {
      const row = { company_id: companyId, date, ...input, computed_at: new Date().toISOString() }
      signals.set(`${companyId}/${date}`, row)
      return row
    },
  } satisfies Store & { down: boolean }
  return store
}
