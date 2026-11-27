// Wikidata adapter core: SPARQL query, client, and normalisation into our own JSON.
// Stateless (no cache): caching is the job of the area's data service (calling rule 6).

export type DatePrecision = 'day' | 'month' | 'year'
export interface Ceo {
  id: string
  name: string | null
  birth_date: string | null // YYYY-MM-DD, only when Wikidata knows the exact day
  birth_date_precision: DatePrecision | null
}
export interface Company {
  id: string
  name: string | null
  ceo: Ceo | null
}

export interface MarketCap {
  amount: number
  currency: 'USD'
  as_of: string // YYYY-MM-DD of the Wikidata measurement
}
export type TopCompany = Company & { market_cap: MarketCap }

type Cell = { value: string }
export type Binding = Partial<Record<'c' | 'cLabel' | 'ceo' | 'ceoLabel' | 'rank' | 'start' | 'dob' | 'prec' | 'amount' | 'when', Cell>>
export type RunQuery = (sparql: string) => Promise<Binding[]>

export class UpstreamError extends Error {
  statusCode = 502
}

const QID = /^Q[1-9]\d{0,9}$/
export const isQid = (s: string) => QID.test(s)

// Findings from the real data (2026-11-27), each one is a rule below:
//  - a company lists ALL past CEOs: keep statements with no end time (P582) and not deprecated;
//  - Nvidia/Apple have several open statements: a `preferred` rank wins, then the latest start time (P580);
//  - some CEOs have no English label (Apple's): the label service falls back to other languages, then to the raw QID, which we turn into null;
//  - birth dates can be year-only placeholders (YYYY-01-01 with precision 9) or duplicated: only an exact, unambiguous day is reported.
export function buildQuery(ids: string[]): string {
  if (!ids.length || !ids.every(isQid)) throw new Error('buildQuery: ids must be valid QIDs') // only validated ids are interpolated
  return `SELECT ?c ?cLabel ?ceo ?ceoLabel ?rank ?start ?dob ?prec WHERE {
  VALUES ?c { ${ids.map((id) => `wd:${id}`).join(' ')} }
  FILTER EXISTS { ?c wdt:P31/wdt:P279* wd:Q4830453 }
  OPTIONAL {
    ?c p:P169 ?st . ?st ps:P169 ?ceo ; wikibase:rank ?rank .
    FILTER (?rank != wikibase:DeprecatedRank)
    FILTER NOT EXISTS { ?st pq:P582 ?end }
    OPTIONAL { ?st pq:P580 ?start }
    OPTIONAL { ?ceo p:P569/psv:P569 ?v . ?v wikibase:timeValue ?dob ; wikibase:timePrecision ?prec . }
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul,it,fr,de,es". }
}`
}

// Current S&P 500 members (P361 -> Q242345, membership not ended) with their dated USD market-cap statements (P2226, unit Q4917)
// measured since `since`. Real-data findings (2026-11-27): only ~100 members have a USD market cap on Wikidata, each with many
// historical statements and some stale or bogus ones (U.S. Bancorp: 1.5T in 2021), hence the date filter; ranking is done in pickMarketCaps.
export function buildTopQuery(since: Date): string {
  const iso = `${since.toISOString().slice(0, 10)}T00:00:00Z` // built from a Date, never from user text
  return `SELECT ?c ?amount ?when ?rank WHERE {
  ?c p:P361 ?m . ?m ps:P361 wd:Q242345 .
  FILTER NOT EXISTS { ?m pq:P582 ?mEnd }
  ?c p:P2226 ?st . ?st wikibase:rank ?rank ; psv:P2226 ?v ; pq:P585 ?when .
  ?v wikibase:quantityAmount ?amount ; wikibase:quantityUnit wd:Q4917 .
  FILTER (?rank != wikibase:DeprecatedRank)
  FILTER (?when >= "${iso}"^^xsd:dateTime)
}`
}

export function sparqlClient(opts: { endpoint?: string; userAgent?: string; timeoutMs?: number } = {}): RunQuery {
  const { endpoint = 'https://query.wikidata.org/sparql', userAgent = 'fin-orbit-wikidata-adapter/0.1 (university project)', timeoutMs = 20000 } = opts
  return async (sparql) => {
    let res: Response
    try {
      res = await fetch(endpoint, {
        method: 'POST',
        headers: { accept: 'application/sparql-results+json', 'content-type': 'application/x-www-form-urlencoded', 'user-agent': userAgent },
        body: new URLSearchParams({ query: sparql }),
        signal: AbortSignal.timeout(timeoutMs),
      })
    } catch (err) {
      throw new UpstreamError(err instanceof Error && err.name === 'TimeoutError' ? 'wikidata timed out' : 'wikidata unreachable')
    }
    if (!res.ok) throw new UpstreamError(`wikidata responded ${res.status}`)
    try {
      return (await res.json()).results.bindings as Binding[]
    } catch {
      throw new UpstreamError('wikidata returned an unreadable response')
    }
  }
}

const qidOf = (uri: string) => uri.slice(uri.lastIndexOf('/') + 1)
const labelOf = (cell?: Cell) => (cell && !isQid(cell.value) ? cell.value : null)
const precisionOf = (p: number): DatePrecision | null => (p >= 11 ? 'day' : p === 10 ? 'month' : p === 9 ? 'year' : null)

export function pickCeo(rows: Binding[]): Ceo | null {
  const open = rows.filter((r) => r.ceo)
  if (!open.length) return null
  const preferred = open.filter((r) => r.rank?.value.endsWith('PreferredRank'))
  const pool = preferred.length ? preferred : open
  const startOf = (r: Binding) => r.start?.value ?? '' // ISO strings sort chronologically; unknown start sorts last
  const best = [...pool].sort((a, b) => startOf(b).localeCompare(startOf(a)))[0]
  const id = qidOf(best.ceo!.value)

  const mine = open.filter((r) => r.ceo && qidOf(r.ceo.value) === id && r.dob && r.prec)
  const bestPrec = Math.max(0, ...mine.map((r) => Number(r.prec!.value)))
  const dates = new Set(mine.filter((r) => Number(r.prec!.value) === bestPrec).map((r) => r.dob!.value.slice(0, 10)))
  const precision = precisionOf(bestPrec)
  return {
    id,
    name: labelOf(best.ceoLabel),
    birth_date: precision === 'day' && dates.size === 1 ? [...dates][0] : null,
    birth_date_precision: precision,
  }
}

// One market cap per company (a `preferred` statement wins, else the most recent), biggest first.
export function pickMarketCaps(rows: Binding[]): ({ id: string } & MarketCap)[] {
  const byCompany = new Map<string, Binding[]>()
  for (const r of rows) if (r.c && r.amount && r.when) byCompany.set(qidOf(r.c.value), [...(byCompany.get(qidOf(r.c.value)) ?? []), r])
  const caps = [...byCompany].map(([id, group]) => {
    const preferred = group.filter((r) => r.rank?.value.endsWith('PreferredRank'))
    const best = [...(preferred.length ? preferred : group)].sort((a, b) => b.when!.value.localeCompare(a.when!.value))[0]
    return { id, amount: Number(best.amount!.value), currency: 'USD' as const, as_of: best.when!.value.slice(0, 10) }
  })
  return caps.filter((c) => Number.isFinite(c.amount)).sort((a, b) => b.amount - a.amount)
}

// Keeps the order of `ids`; ids that are not a business on Wikidata are simply absent (the query filters them out).
export function toCompanies(rows: Binding[], ids: string[]): Company[] {
  const byCompany = new Map<string, Binding[]>()
  for (const r of rows) if (r.c) byCompany.set(qidOf(r.c.value), [...(byCompany.get(qidOf(r.c.value)) ?? []), r])
  return ids.flatMap((id) => {
    const group = byCompany.get(id)
    return group ? [{ id, name: labelOf(group[0].cLabel), ceo: pickCeo(group) }] : []
  })
}
