// Reactive state store for the multi-step quote wizard (persisted in sessionStorage so a login redirect keeps the quote).
import { reactive } from 'vue'
import type {
  BuildingDetails,
  CoverageType,
  EsaInsuranceType,
  EsaRiskObject,
  EventDetails,
  InsuredSubject,
  PersonDetails,
  PolicyResponse,
  PolicyType,
  QuoteResponse,
} from '../types/insurance'

export interface ConfiguredEsaItem {
  asteroid: EsaRiskObject
  insurance_type: EsaInsuranceType
  coverage_type: CoverageType
  coverage_amount: number
  insured_subject: InsuredSubject
}

export interface RangeDraft {
  start_date: string
  end_date: string
  coverage_type: CoverageType
  coverage_amount: number
  insured_subject: InsuredSubject
}

export function createEmptySubject(coverageType: CoverageType): InsuredSubject {
  if (coverageType === 1) {
    return { first_name: '', last_name: '', birth_place: '', birth_date: '', tax_code: '' } satisfies PersonDetails
  }
  if (coverageType === 2) {
    return { address: '', city: '', postal_code: '' } satisfies BuildingDetails
  }
  return { event_name: '', location: '', event_date: '' } satisfies EventDetails
}

function defaultRangeDates(): { start: string; end: string } {
  const start = new Date()
  start.setDate(start.getDate() + 1)
  const end = new Date(start)
  end.setDate(end.getDate() + 6)
  return {
    start: start.toISOString().slice(0, 10),
    end: end.toISOString().slice(0, 10),
  }
}

interface StoreState {
  step: number
  policyType: PolicyType
  rangeDraft: RangeDraft
  esaItems: ConfiguredEsaItem[]
  quoteResponse: QuoteResponse | null
  policyResponse: PolicyResponse | null
}

const STORAGE_KEY = 'fo.insurance.quoteStore'

function initialState(): StoreState {
  const dates = defaultRangeDates()
  return {
    step: 1,
    policyType: 'esa',
    rangeDraft: {
      start_date: dates.start,
      end_date: dates.end,
      coverage_type: 1,
      coverage_amount: 100000,
      insured_subject: createEmptySubject(1),
    },
    esaItems: [],
    quoteResponse: null,
    policyResponse: null,
  }
}

function loadState(): StoreState {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    if (!raw) return initialState()
    const parsed = JSON.parse(raw) as Partial<StoreState>
    const base = initialState()
    const quoteResponse = parsed.quoteResponse ?? null
    const policyResponse = parsed.policyResponse ?? null
    const rawStep = typeof parsed.step === 'number' ? parsed.step : base.step
    // Don't allow step 3 (review) if there's no quote or policy response, because the user could have cleared the quote by changing the policy type or ESA items.
    const safeStep = rawStep >= 3 && !quoteResponse && !policyResponse ? 1 : rawStep
    return {
      step: safeStep,
      policyType: parsed.policyType === 'range' || parsed.policyType === 'esa' ? parsed.policyType : base.policyType,
      rangeDraft: parsed.rangeDraft ?? base.rangeDraft,
      esaItems: Array.isArray(parsed.esaItems) ? parsed.esaItems : base.esaItems,
      quoteResponse,
      policyResponse,
    }
  } catch {
    return initialState()
  }
}

const state = reactive<StoreState>(loadState())

function clearStorage(): void {
  try {
    sessionStorage.removeItem(STORAGE_KEY)
  } catch {
    // ignore storage errors
  }
}

function persist(): void {
  try {
    if (state.policyResponse) {
      sessionStorage.removeItem(STORAGE_KEY)
      return
    }
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch {
    // ignore storage errors
  }
}

export function formatSubjectSummary(subject: InsuredSubject | null | undefined): string {
  if (!subject) return '—'
  if ('first_name' in subject) return `${subject.first_name} ${subject.last_name}`.trim()
  if ('address' in subject) return [subject.address, subject.city].filter(Boolean).join(', ')
  return subject.event_name
}

export function sanitizeSubject(coverageType: CoverageType, subject: InsuredSubject): InsuredSubject {
  if (coverageType === 1 && 'first_name' in subject) {
    const out: PersonDetails = {
      first_name: subject.first_name.trim(),
      last_name: subject.last_name.trim(),
      birth_place: subject.birth_place.trim(),
      birth_date: subject.birth_date,
    }
    if (subject.tax_code?.trim()) out.tax_code = subject.tax_code.trim()
    return out
  }
  if (coverageType === 2 && 'address' in subject) {
    const out: BuildingDetails = { address: subject.address.trim() }
    if (subject.city?.trim()) out.city = subject.city.trim()
    if (subject.postal_code?.trim()) out.postal_code = subject.postal_code.trim()
    return out
  }
  const ev = subject as EventDetails
  const out: EventDetails = { event_name: ev.event_name.trim() }
  if (ev.location?.trim()) out.location = ev.location.trim()
  if (ev.event_date?.trim()) out.event_date = ev.event_date.trim()
  return out
}

export function useQuoteStore() {
  function setStep(step: number): void {
    state.step = step
    persist()
  }

  function setPolicyType(type: PolicyType): void {
  if (state.policyResponse) {
    Object.assign(state, initialState())
  }
  state.policyType = type
  state.quoteResponse = null
  state.policyResponse = null
  if (state.step >= 3) {
    state.step = 1
  }
  persist()
}

  function addOrUpdateEsaItem(item: ConfiguredEsaItem): void {
    const idx = state.esaItems.findIndex((i) => i.asteroid.designation === item.asteroid.designation)
    if (idx >= 0) state.esaItems[idx] = item
    else state.esaItems.push(item)
    state.quoteResponse = null
    persist()
  }

  function removeEsaItem(designation: string): void {
    state.esaItems = state.esaItems.filter((i) => i.asteroid.designation !== designation)
    state.quoteResponse = null
    persist()
  }

  function getEsaItem(designation: string): ConfiguredEsaItem | undefined {
    return state.esaItems.find((i) => i.asteroid.designation === designation)
  }

  function getExistingSubjectsByType(coverageType: CoverageType): Array<{ label: string; value: InsuredSubject }> {
    const seen = new Set<string>()
    const result: Array<{ label: string; value: InsuredSubject }> = []
    for (const item of state.esaItems) {
      if (item.coverage_type !== coverageType) continue
      const key = JSON.stringify(item.insured_subject)
      if (seen.has(key)) continue
      seen.add(key)
      result.push({
        label: formatSubjectSummary(item.insured_subject),
        value: JSON.parse(key) as InsuredSubject,
      })
    }
    return result
  }

  function setQuoteResponse(quote: QuoteResponse | null): void {
    state.quoteResponse = quote
    persist()
  }

  function setPolicyResponse(policy: PolicyResponse | null): void {
    state.policyResponse = policy
    if (policy) {
      const fresh = initialState()
      state.esaItems = fresh.esaItems
      state.rangeDraft = fresh.rangeDraft
      state.quoteResponse = null
    }
    persist()
  }

  function reset(): void {
    Object.assign(state, initialState())
    clearStorage()
  }

  return {
    state,
    persist,
    setStep,
    setPolicyType,
    addOrUpdateEsaItem,
    removeEsaItem,
    getEsaItem,
    getExistingSubjectsByType,
    setQuoteResponse,
    setPolicyResponse,
    reset,
  }
}