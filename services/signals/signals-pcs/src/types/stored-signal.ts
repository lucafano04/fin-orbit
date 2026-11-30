import type { SignalInput } from './signal-input.ts'

// Cached final signal as returned by signals-data-service
export type StoredSignal = SignalInput & {
  company_id: string
  date: string
  computed_at: string
}
