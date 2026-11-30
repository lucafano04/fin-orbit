import type { Sign } from './sign.ts'

export interface Horoscope {
  sign: Sign
  period: 'daily'
  date: string // YYYY-MM-DD the source says the text is for
  text: string
}
