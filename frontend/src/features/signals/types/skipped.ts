import type { UnavailableReason } from './unavailable-reason'

// a company of the ranking that has no signal
export interface Skipped {
  company_id: string
  company_name: string | null
  reason: Extract<UnavailableReason, 'ceo_not_found' | 'birth_date_unknown'>
}
