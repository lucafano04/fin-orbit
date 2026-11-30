import type { Sign } from './sign.ts'

// Daily horoscope as returned by horoscope-adapter
export interface Horoscope {
  sign: Sign
  period: 'daily'
  date: string // YYYY-MM-DD the source says the text is for
  text: string
}
