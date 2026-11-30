import type { Sign } from './sign.ts'
import type { SignalValue } from './signal-value.ts'

// What this service answers for one company: identical whether it was computed now or read from the cache
export interface SignalResult {
  company_id: string
  date: string // day the signal is for (UTC)
  ceo: { id: string; name: string | null }
  sign: Sign // zodiac sign of the CEO
  horoscope_date: string // day of the horoscope that was analysed
  score: number
  signal: SignalValue
  computed_at: string
  cached: boolean // true when it came from signals-data-service
}
