// Typed REST client for insurance-pcs (proxied via /api/insurance -> insurance-pcs:8100).
import { api, ApiError } from '@/boot/api'
import type {
  EsaQuoteRequest,
  EsaRiskResponse,
  PolicyRequest,
  PolicyResponse,
  QuoteResponse,
  RangeQuoteRequest,
} from './types/insurance'

export function getEsaRisk(params: { limit?: number; offset?: number } = {}): Promise<EsaRiskResponse> {
  const query = new URLSearchParams()
  if (params.limit !== undefined) query.set('limit', String(params.limit))
  if (params.offset !== undefined) query.set('offset', String(params.offset))
  const qs = query.toString()
  return api<EsaRiskResponse>(`/insurance/neos/esa-risk${qs ? `?${qs}` : ''}`)
}

export function createEsaQuote(payload: EsaQuoteRequest): Promise<QuoteResponse> {
  return api<QuoteResponse>('/insurance/quotes/esa', { method: 'POST', body: payload })
}

export function createRangeQuote(payload: RangeQuoteRequest): Promise<QuoteResponse> {
  return api<QuoteResponse>('/insurance/quotes/range', { method: 'POST', body: payload })
}

export function listQuotes(): Promise<QuoteResponse[]> {
  return api<QuoteResponse[]>('/insurance/quotes')
}

export function createPolicy(payload: PolicyRequest): Promise<PolicyResponse> {
  return api<PolicyResponse>('/insurance/policies', { method: 'POST', body: payload })
}

export function listPolicies(): Promise<PolicyResponse[]> {
  return api<PolicyResponse[]>('/insurance/policies')
}

function readStoredToken(): string | null {
  try {
    const raw = localStorage.getItem('fo.session')
    if (!raw) return null
    const parsed = JSON.parse(raw) as { token?: unknown }
    return typeof parsed?.token === 'string' ? parsed.token : null
  } catch {
    return null
  }
}

export async function downloadPolicyPdf(policyId: string): Promise<Blob> {
  const token = readStoredToken()
  const headers: Record<string, string> = { Accept: 'application/pdf' }
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`/api/insurance/policies/${policyId}/pdf`, { headers })
  if (!response.ok) {
    let message = `HTTP ${response.status}`
    try {
      const data = (await response.json()) as { error?: { message?: string }; detail?: string }
      message = data?.error?.message ?? (typeof data?.detail === 'string' ? data.detail : message)
    } catch {
      // ignore non-JSON error body
    }
    throw new ApiError(response.status, 'pdf_error', message)
  }
  return response.blob()
}
