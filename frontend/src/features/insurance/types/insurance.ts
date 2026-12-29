// TypeScript interfaces mirroring insurance-pcs Pydantic schemas:
// - app/schemas/neo.py
// - app/schemas/quote.py
// - app/schemas/policy.py

export type CoverageType = 1 | 2 | 3 // 1: Person, 2: Building, 3: Event
export type EsaInsuranceType = 'exact' | 'cum'
export type PolicyType = 'range' | 'esa'

export interface PersonDetails {
  first_name: string
  last_name: string
  birth_place: string
  birth_date: string // YYYY-MM-DD
  tax_code?: string | null
}

export interface BuildingDetails {
  address: string
  city?: string | null
  postal_code?: string | null
}

export interface EventDetails {
  event_name: string
  location?: string | null
  event_date?: string | null // YYYY-MM-DD
}

export type InsuredSubject = PersonDetails | BuildingDetails | EventDetails

export interface EsaRiskObject {
  designation: string
  name: string | null
  diameter_m: number | null
  diameter_estimated: boolean
  vi_max_at: string
  impact_probability_max: number
  palermo_scale_max: number | null
  torino_scale: number | null
  velocity_km_s: number | null
  years_range: string
  impact_probability_cum: number
  palermo_scale_cum: number | null
}

export interface EsaRiskResponse {
  source: 'cache' | 'esa-api'
  stale: boolean
  fetched_at: string
  expires_at: string | null
  total: number
  items: EsaRiskObject[]
}

export interface NasaCloseApproachObject {
  neo_id: string
  name: string
  is_potentially_hazardous: boolean
  estimated_diameter_m_min: number | null
  estimated_diameter_m_max: number | null
  close_approach_at: string
  miss_distance_km: number | null
  miss_distance_lunar: number | null
  relative_velocity_km_s: number | null
  orbiting_body: string
}

export interface EsaQuoteItemRequest {
  designation: string
  insurance_type: EsaInsuranceType
  coverage_amount: number
  coverage_type: CoverageType
  insured_subject: InsuredSubject
}

export interface EsaQuoteRequest {
  items: EsaQuoteItemRequest[]
}

export interface RangeQuoteRequest {
  start_date: string // YYYY-MM-DD
  end_date: string   // YYYY-MM-DD
  coverage_amount: number
  coverage_type: CoverageType
  insured_subject: InsuredSubject
}

export interface EsaCoverageResponseItem {
  insurance_type: EsaInsuranceType
  coverage_amount: number
  coverage_type: CoverageType
  coverage_start_date: string
  coverage_end_date: string
  premium: number
  insured_subject?: InsuredSubject | null
  object: EsaRiskObject
}

export interface EsaCoverageResponse {
  total_premium: number
  coverage_start_date: string
  coverage_end_date: string
  items: EsaCoverageResponseItem[]
}

export interface NasaCoverageResponseItem {
  insurance_type: 'range'
  premium: number
  object: NasaCloseApproachObject
}

export interface RangeCoverageResponse {
  total_premium: number
  coverage_amount: number
  coverage_type: CoverageType
  coverage_start_date: string
  coverage_end_date: string
  duration_days: number
  insured_subject?: InsuredSubject | null
  nasa_items: NasaCoverageResponseItem[]
  esa_items: EsaCoverageResponseItem[]
}

export interface QuoteResponse {
  id: string
  user_id: string | null
  quote_type: PolicyType
  total_premium: number
  created_at: string
  expires_at: string
  status: 'open' | 'converted' | 'rejected'
  coverage: RangeCoverageResponse | EsaCoverageResponse
}

export interface PolicyRequest {
  quote_id: string
}

export interface PolicyResponse {
  id: string
  quote_id: string
  user_id: string | null
  policy_type: PolicyType
  total_premium: number
  coverage_start_date: string
  coverage_end_date: string
  created_at: string
  expires_at: string
  status: 'active' | 'expired' | 'cancelled'
  coverage: RangeCoverageResponse | EsaCoverageResponse
}

export const COVERAGE_TYPE_META: Record<
  CoverageType,
  { label: string; color: string; hex: string; icon: string }
> = {
  1: { label: 'Person', color: 'positive', hex: '#097705', icon: 'person' },
  2: { label: 'Building', color: 'warning', hex: '#D98628', icon: 'apartment' },
  3: { label: 'Event', color: 'deep-purple', hex: '#6D28D9', icon: 'celebration' },
}
