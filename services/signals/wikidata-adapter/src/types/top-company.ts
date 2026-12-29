import type { Company } from './company.ts'
import type { MarketCap } from './market-cap.ts'

export type TopCompany = Company & { market_cap: MarketCap }
