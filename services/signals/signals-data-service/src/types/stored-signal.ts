import type { SignalInput } from './signal-input.ts'

// The final signal of a company for one day
export type StoredSignal = SignalInput & {
  company_id: string // Wikidata QID
  date: string // YYYY-MM-DD the signal is for
  computed_at: string // ISO timestamp of the last write
}
