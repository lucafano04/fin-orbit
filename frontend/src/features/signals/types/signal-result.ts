import type { SignalValue } from './signal-value'

export interface SignalResult {
  company_id: string
  date: string // day the signal is for (UTC)
  ceo: { id: string; name: string | null }
  sign: string
  horoscope_date: string
  score: number // -1..1
  signal: SignalValue
  computed_at: string
  cached: boolean
}
