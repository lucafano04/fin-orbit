import type { Sign } from './sign.ts'

// Cached horoscope text of one sign for one day (as dated by the horoscope source)
export interface StoredHoroscope {
  sign: Sign
  date: string // YYYY-MM-DD
  text: string
  fetched_at: string // ISO timestamp of the last write
}
