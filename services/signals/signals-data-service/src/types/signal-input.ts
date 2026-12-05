import type { Sign } from './sign.ts'
import type { SignalValue } from './signal-value.ts'

// What the PCS sends once it has computed the final signal of a company
export interface SignalInput {
  ceo_id: string // Wikidata QID
  ceo_name: string | null
  company_name: string | null
  sign: Sign // zodiac sign of the CEO
  horoscope_date: string // YYYY-MM-DD of the horoscope that was analysed
  score: number // -1..1
  signal: SignalValue
}
