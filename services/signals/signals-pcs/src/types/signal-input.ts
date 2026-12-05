import type { Sign } from './sign.ts'
import type { SignalValue } from './signal-value.ts'

// Body of PUT /signals/{company_id}/{date} on signals-data-service
export interface SignalInput {
  ceo_id: string
  ceo_name: string | null
  company_name: string | null
  sign: Sign
  horoscope_date: string
  score: number
  signal: SignalValue
}
