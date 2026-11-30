import type { SkipReason } from './skip-reason.ts'

// A company of the top list that is left out, and why
export interface Skipped {
  company_id: string
  company_name: string | null
  reason: SkipReason
}
