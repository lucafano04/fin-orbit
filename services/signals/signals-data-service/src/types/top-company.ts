import type { CeoInfo } from './ceo-info.ts'
import type { MarketCap } from './market-cap.ts'

// One entry of the market-cap ranking, as produced by wikidata-adapter (GET /companies/top)
export interface TopCompany {
  id: string // Wikidata QID
  name: string | null
  ceo: CeoInfo | null
  market_cap: MarketCap
}
