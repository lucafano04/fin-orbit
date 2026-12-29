import type { Sign } from './types/sign.ts'

// Tropical zodiac. Each entry: the sign that STARTS on [month, day] and lasts until the next entry.
const STARTS: [month: number, day: number, sign: Sign][] = [
  [1, 20, 'aquarius'], [2, 19, 'pisces'], [3, 21, 'aries'], [4, 20, 'taurus'], [5, 21, 'gemini'], [6, 21, 'cancer'],
  [7, 23, 'leo'], [8, 23, 'virgo'], [9, 23, 'libra'], [10, 23, 'scorpio'], [11, 22, 'sagittarius'], [12, 22, 'capricorn'],
]

// `birthDate` is YYYY-MM-DD (already validated by wikidata-adapter: exact day only)
export function zodiacSign(birthDate: string): Sign {
  const [, m, d] = birthDate.split('-').map(Number)
  const started = STARTS.filter(([month, day]) => month < m || (month === m && day <= d))
  return (started.at(-1) ?? STARTS.at(-1)!)[2] // before 20 January: still Capricorn from the previous December
}
