import type { SignalResult } from './signal-result'

// GET /signals/{company_id}
export interface CompanySignal extends SignalResult {
  disclaimer: string
  company_name: string | null
  horoscope_text: string | null // null when it is no longer cached
}
