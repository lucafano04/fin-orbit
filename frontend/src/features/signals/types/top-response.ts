import type { Skipped } from './skipped'
import type { TopItem } from './top-item'

// GET /signals/top
export interface TopResponse {
  disclaimer: string
  date: string
  ranking_cached: boolean
  items: TopItem[] // biggest market cap first
  skipped: Skipped[]
}
