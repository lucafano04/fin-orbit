import type { CompanyInfo } from './company-info.ts'
import type { MarketCap } from './market-cap.ts'

export type TopCompanyInfo = CompanyInfo & { market_cap: MarketCap }
