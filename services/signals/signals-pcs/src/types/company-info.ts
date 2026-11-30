import type { CeoInfo } from './ceo-info.ts'

// Company as returned by wikidata-adapter
export interface CompanyInfo {
  id: string // Wikidata QID
  name: string | null
  ceo: CeoInfo | null
}
