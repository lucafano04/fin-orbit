import type { TopCompany } from './top-company.ts'

// The market-cap ranking cached for one day, biggest first
export interface StoredTop {
  date: string // YYYY-MM-DD the ranking was taken for
  items: TopCompany[]
  fetched_at: string // ISO timestamp of the last write
}
