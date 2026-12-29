import type { SignalResult } from './signal-result.ts'

// GET /signals/{company_id}
export type CompanySignalResult = SignalResult & {
  company_name: string | null
  horoscope_text: string | null // null when no longer cached
}
