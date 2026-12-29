import type { SignalResult } from './signal-result'

export interface TopItem extends SignalResult {
  company_name: string | null
  market_cap: { amount: number; currency: 'USD'; as_of: string }
}
