import type { MarketCap } from './market-cap.ts'
import type { SignalResult } from './signal-result.ts'

export type TopSignalResult = SignalResult & { company_name: string | null; market_cap: MarketCap }
