import { UpstreamError } from '../src/upstream-error.ts'
import type { Clients } from '../src/types/clients.ts'
import type { CompanyInfo } from '../src/types/company-info.ts'
import type { Sign } from '../src/types/sign.ts'
import type { StoredHoroscope } from '../src/types/stored-horoscope.ts'
import type { StoredSignal } from '../src/types/stored-signal.ts'
import type { StoredTop } from '../src/types/stored-top.ts'
import type { TopCompanyInfo } from '../src/types/top-company-info.ts'

export const NOW = new Date('2026-11-30T10:00:00Z')
export const TODAY = '2026-11-30'

export const company = (id: string, name: string, birth: string | null = '1975-05-19', ceoName: string | null = 'Some CEO'): CompanyInfo => ({
  id, name, ceo: { id: `Q${id.slice(1)}9`, name: ceoName, birth_date: birth, birth_date_precision: birth ? 'day' : 'year' },
})
export const topCompany = (id: string, name: string, birth: string | null = '1975-05-19'): TopCompanyInfo => ({
  ...company(id, name, birth), market_cap: { amount: 1e12, currency: 'USD', as_of: TODAY },
})

// Four fake services that record every call as "service.method:args" and the request ids they received.
export function fakes(data: { companies?: CompanyInfo[]; top?: TopCompanyInfo[]; horoscopeDate?: string } = {}) {
  const calls: string[] = []
  const reqIds = new Set<string>()
  const state = { cacheDown: false, sentimentDown: false, wikidataDown: false, horoscopeDown: false }
  const horoscopes = new Map<string, StoredHoroscope>()
  const signals = new Map<string, StoredSignal>()
  const tops = new Map<string, StoredTop>()
  const log = (call: string, reqId: string) => (calls.push(call), reqIds.add(reqId))
  const cache = (call: string, reqId: string) => {
    log(call, reqId)
    if (state.cacheDown) throw new UpstreamError('signals-data-service unreachable')
  }

  const clients: Clients = {
    wikidata: {
      async companies(ids, reqId) {
        log(`wikidata.companies:${ids}`, reqId)
        if (state.wikidataDown) throw new UpstreamError('wikidata-adapter unreachable')
        return (data.companies ?? []).filter((c) => ids.includes(c.id))
      },
      async top(limit, reqId) {
        log(`wikidata.top:${limit}`, reqId)
        if (state.wikidataDown) throw new UpstreamError('wikidata-adapter unreachable')
        return (data.top ?? []).slice(0, limit)
      },
    },
    horoscopes: {
      async daily(sign, reqId) {
        log(`horoscopes.daily:${sign}`, reqId)
        if (state.horoscopeDown) throw new UpstreamError('horoscope-adapter unreachable')
        await new Promise((r) => setTimeout(r, 5)) // so that concurrent callers really overlap
        return { sign, period: 'daily', date: data.horoscopeDate ?? TODAY, text: `Great success for ${sign} today.` }
      },
    },
    cache: {
      async getTop(date, reqId) {
        cache(`cache.getTop:${date}`, reqId)
        return tops.get(date) ?? null
      },
      async putTop(date, items, reqId) {
        cache(`cache.putTop:${date}`, reqId)
        const row = { date, items, fetched_at: NOW.toISOString() }
        tops.set(date, row)
        return row
      },
      async getHoroscope(sign, date, reqId) {
        cache(`cache.getHoroscope:${sign}/${date}`, reqId)
        return horoscopes.get(`${sign}/${date}`) ?? null
      },
      async putHoroscope(sign: Sign, date, text, reqId) {
        cache(`cache.putHoroscope:${sign}/${date}`, reqId)
        const row = { sign, date, text, fetched_at: NOW.toISOString() }
        horoscopes.set(`${sign}/${date}`, row)
        return row
      },
      async getSignal(companyId, date, reqId) {
        cache(`cache.getSignal:${companyId}/${date}`, reqId)
        return signals.get(`${companyId}/${date}`) ?? null
      },
      async putSignal(companyId, date, input, reqId) {
        cache(`cache.putSignal:${companyId}/${date}`, reqId)
        const row = { company_id: companyId, date, ...input, computed_at: NOW.toISOString() }
        signals.set(`${companyId}/${date}`, row)
        return row
      },
    },
    sentiment: {
      async analyze(text, reqId) {
        log('sentiment.analyze', reqId)
        if (state.sentimentDown) throw new UpstreamError('sentiment-service unreachable')
        return text.includes('Great') ? { score: 0.8, signal: 'buy' } : { score: 0.45, signal: 'hold' }
      },
    },
  }
  return { clients, calls, reqIds, state, horoscopes, signals, tops }
}
