import type { Sign } from './sign.ts'

// Cached horoscope as returned by signals-data-service
export interface StoredHoroscope {
  sign: Sign
  date: string
  text: string
  fetched_at: string
}
