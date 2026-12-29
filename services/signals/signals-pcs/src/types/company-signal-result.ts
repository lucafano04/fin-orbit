import type { SignalResult } from './signal-result.ts'

// What GET /signals/{company_id} answers: the signal plus what a page about one company shows
export type CompanySignalResult = SignalResult & {
  company_name: string | null
  horoscope_text: string | null // the text that was analysed; null when it is no longer cached
}
