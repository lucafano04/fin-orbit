// company -> CEO (wikidata) -> zodiac sign -> horoscope -> sentiment -> signal
// Signals and horoscopes are cached, if the cache is down we go on without it
import { zodiacSign } from './zodiac.ts'
import type { BatchOutcome } from './types/batch-outcome.ts'
import type { Clients } from './types/clients.ts'
import type { CompanyInfo } from './types/company-info.ts'
import type { CompanyOutcome } from './types/company-outcome.ts'
import type { Favourite } from './types/favourite.ts'
import type { FavouriteView } from './types/favourite-view.ts'
import type { Horoscope } from './types/horoscope.ts'
import type { Outcome } from './types/outcome.ts'
import type { Sign } from './types/sign.ts'
import type { SignalInput } from './types/signal-input.ts'
import type { SignalResult } from './types/signal-result.ts'
import type { Skipped } from './types/skipped.ts'
import type { StoredSignal } from './types/stored-signal.ts'
import type { TopCompanyInfo } from './types/top-company-info.ts'
import type { TopSignalResult } from './types/top-signal-result.ts'

// 30 companies take 15 s on wikidata and 50 time out. 25 are enough for a top 15,
// about 30% of the CEOs have no exact birth date
const CANDIDATES = 25
// max ids per call of wikidata-adapter
const WIKIDATA_BATCH = 25
// max favourites per user, each new one is a wikidata call
export const MAX_FAVOURITES = 50

type Log = { warn(obj: unknown, msg?: string): void }
// state of a single request
type Ctx = { today: string; reqId: string; horoscopes: Map<Sign, Promise<Horoscope>>; cacheDown: boolean }

const fromStored = (s: StoredSignal, cached: boolean): SignalResult => ({
  company_id: s.company_id, date: s.date, ceo: { id: s.ceo_id, name: s.ceo_name }, sign: s.sign,
  horoscope_date: s.horoscope_date, score: s.score, signal: s.signal, computed_at: s.computed_at, cached,
})

// signals-data-service refuses names over 200 characters
const cut = (name: string | null) => name?.slice(0, 200) ?? null

export function createFlow(c: Clients, now: () => Date, log: Log) {
  const newCtx = (reqId: string): Ctx => ({ today: now().toISOString().slice(0, 10), reqId, horoscopes: new Map(), cacheDown: false })

  async function viaCache<T>(ctx: Ctx, what: string, fn: () => Promise<T>, fallback: T): Promise<T> {
    if (ctx.cacheDown) return fallback
    try {
      return await fn()
    } catch (err) {
      ctx.cacheDown = true
      log.warn({ err }, `signals-data-service unavailable (${what}), continuing without cache`)
      return fallback
    }
  }

  function horoscopeOf(sign: Sign, ctx: Ctx): Promise<Horoscope> {
    let p = ctx.horoscopes.get(sign)
    if (!p) {
      p = (async () => {
        const hit = await viaCache(ctx, 'getHoroscope', () => c.cache.getHoroscope(sign, ctx.today, ctx.reqId), null)
        if (hit) return { sign, period: 'daily' as const, date: hit.date, text: hit.text }
        const fresh = await c.horoscopes.daily(sign, ctx.reqId)
        await viaCache(ctx, 'putHoroscope', () => c.cache.putHoroscope(sign, fresh.date, fresh.text, ctx.reqId), null)
        return fresh
      })()
      ctx.horoscopes.set(sign, p)
    }
    return p
  }

  async function compute(company: CompanyInfo, ctx: Ctx): Promise<Outcome> {
    const ceo = company.ceo
    if (!ceo) return { ok: false, reason: 'ceo_not_found' }
    if (!ceo.birth_date) return { ok: false, reason: 'birth_date_unknown' }
    const sign = zodiacSign(ceo.birth_date)
    const horoscope = await horoscopeOf(sign, ctx)
    const { score, signal } = await c.sentiment.analyze(horoscope.text, ctx.reqId)
    const input: SignalInput = { ceo_id: ceo.id, ceo_name: cut(ceo.name), company_name: cut(company.name), sign, horoscope_date: horoscope.date, score, signal }
    const local: SignalResult = { company_id: company.id, date: ctx.today, ceo: { id: ceo.id, name: ceo.name }, sign, horoscope_date: horoscope.date, score, signal, computed_at: now().toISOString(), cached: false }

    // around midnight the source can still have yesterday's horoscope, don't save it as today's
    if (horoscope.date !== ctx.today) return { ok: true, result: local }
    const stored = await viaCache(ctx, 'putSignal', () => c.cache.putSignal(company.id, ctx.today, input, ctx.reqId), null)
    return { ok: true, result: stored ? fromStored(stored, false) : local }
  }

  // one company, with name and horoscope text
  async function forCompany(companyId: string, reqId: string): Promise<CompanyOutcome> {
    const ctx = newCtx(reqId)
    const hit = await viaCache(ctx, 'getSignal', () => c.cache.getSignal(companyId, ctx.today, reqId), null)
    if (hit) {
      const h = await viaCache(ctx, 'getHoroscope', () => c.cache.getHoroscope(hit.sign, hit.horoscope_date, reqId), null)
      return { ok: true, result: { ...fromStored(hit, true), company_name: hit.company_name ?? null, horoscope_text: h?.text ?? null } }
    }
    const [company] = await c.wikidata.companies([companyId], reqId)
    if (!company) return { ok: false, reason: 'company_not_found' }
    const out = await compute(company, ctx)
    if (!out.ok) return out
    const h = await ctx.horoscopes.get(out.result.sign)
    return { ok: true, result: { ...out.result, company_name: company.name, horoscope_text: h?.text ?? null } }
  }

  // ranking of the day, saved in full so it works for any limit
  async function rankingOf(ctx: Ctx): Promise<{ candidates: TopCompanyInfo[]; cached: boolean }> {
    const hit = await viaCache(ctx, 'getTop', () => c.cache.getTop(ctx.today, ctx.reqId), null)
    if (hit) return { candidates: hit.items, cached: true }
    const candidates = await c.wikidata.top(CANDIDATES, ctx.reqId)
    if (candidates.length) await viaCache(ctx, 'putTop', () => c.cache.putTop(ctx.today, candidates, ctx.reqId), null)
    return { candidates, cached: false }
  }

  // companies whose CEO has no exact birth date go in skipped
  async function top(limit: number, reqId: string): Promise<{ date: string; ranking_cached: boolean; items: TopSignalResult[]; skipped: Skipped[] }> {
    const ctx = newCtx(reqId)
    const { candidates, cached: rankingCached } = await rankingOf(ctx)
    const selected: typeof candidates = []
    const skipped: Skipped[] = []
    for (const co of candidates) {
      if (selected.length === limit) break
      const reason = !co.ceo ? 'ceo_not_found' : !co.ceo.birth_date ? 'birth_date_unknown' : null
      if (reason) skipped.push({ company_id: co.id, company_name: co.name, reason })
      else selected.push(co)
    }
    const outcomes = await Promise.all(
      selected.map(async (co) => {
        const hit = await viaCache(ctx, 'getSignal', () => c.cache.getSignal(co.id, ctx.today, reqId), null)
        return { co, out: hit ? ({ ok: true, result: fromStored(hit, true) } as Outcome) : await compute(co, ctx) }
      }),
    )
    const items: TopSignalResult[] = []
    for (const { co, out } of outcomes) {
      if (out.ok) items.push({ ...out.result, company_name: co.name, market_cap: co.market_cap })
      else skipped.push({ company_id: co.id, company_name: co.name, reason: out.reason })
    }
    return { date: ctx.today, ranking_cached: rankingCached, items, skipped }
  }

  // used for the favourites: the ones not in cache share the wikidata calls
  async function forCompanies(ids: string[], reqId: string): Promise<BatchOutcome[]> {
    const ctx = newCtx(reqId)
    const hits = await Promise.all(ids.map((id) => viaCache(ctx, 'getSignal', () => c.cache.getSignal(id, ctx.today, reqId), null)))
    const infos = new Map<string, CompanyInfo>()
    const lookupFailed = new Set<string>()
    const missing = ids.filter((_, i) => !hits[i])
    const chunks = Array.from({ length: Math.ceil(missing.length / WIKIDATA_BATCH) }, (_, k) => missing.slice(k * WIKIDATA_BATCH, (k + 1) * WIKIDATA_BATCH))
    await Promise.all(
      chunks.map(async (chunk) => {
        try {
          for (const co of await c.wikidata.companies(chunk, reqId)) infos.set(co.id, co)
        } catch (err) {
          log.warn({ err }, 'wikidata lookup failed for a batch of favourites')
          for (const id of chunk) lookupFailed.add(id)
        }
      }),
    )
    return Promise.all(
      ids.map(async (id, i): Promise<BatchOutcome> => {
        const hit = hits[i]
        if (hit) return { ok: true, result: fromStored(hit, true) }
        if (lookupFailed.has(id)) return { ok: false, reason: 'upstream_error' }
        const info = infos.get(id)
        if (!info) return { ok: false, reason: 'company_not_found' }
        try {
          return await compute(info, ctx)
        } catch (err) {
          log.warn({ err }, `signal of ${id} failed`)
          return { ok: false, reason: 'upstream_error' }
        }
      }),
    )
  }

  // favourites

  async function listFavourites(userId: string, reqId: string): Promise<FavouriteView[]> {
    const mine = await c.favourites.list(userId, reqId)
    const outcomes = await forCompanies(mine.map((f) => f.company_id), reqId)
    return mine.map((f, i) => {
      const out = outcomes[i]
      return { ...f, signal: out.ok ? out.result : null, unavailable_reason: out.ok ? null : out.reason }
    })
  }

  // wikidata is asked only if the company is not in the list yet
  async function addFavourite(userId: string, companyId: string, reqId: string): Promise<{ ok: true; favourite: Favourite } | { ok: false; reason: 'company_not_found' | 'limit_reached' }> {
    const mine = await c.favourites.list(userId, reqId)
    const existing = mine.find((f) => f.company_id === companyId)
    if (existing) return { ok: true, favourite: existing }
    if (mine.length >= MAX_FAVOURITES) return { ok: false, reason: 'limit_reached' }
    const [company] = await c.wikidata.companies([companyId], reqId)
    if (!company) return { ok: false, reason: 'company_not_found' }
    return { ok: true, favourite: await c.favourites.put(userId, companyId, company.name, reqId) }
  }

  const removeFavourite = (userId: string, companyId: string, reqId: string) => c.favourites.remove(userId, companyId, reqId)

  return { forCompany, top, listFavourites, addFavourite, removeFavourite }
}
export type Flow = ReturnType<typeof createFlow>
