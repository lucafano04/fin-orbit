import type { TopCompanyInfo } from './top-company-info.ts'

// Cached market-cap ranking of a day as returned by signals-data-service
export interface StoredTop {
  date: string
  items: TopCompanyInfo[]
  fetched_at: string
}
