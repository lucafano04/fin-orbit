import { describe, expect, it } from 'vitest'
import { zodiacSign } from '../src/zodiac.ts'

describe('zodiacSign', () => {
  it.each([
    // the CEOs of the 2026-11-27 top 10
    ['1975-05-19', 'taurus'], ['1967-08-19', 'leo'], ['1972-06-10', 'gemini'], ['1963-02-17', 'aquarius'], ['1968-01-13', 'capricorn'],
    ['1971-06-28', 'cancer'], ['1984-05-14', 'taurus'], ['1962-06-01', 'gemini'], ['1956-03-13', 'pisces'], ['1969-11-07', 'scorpio'],
    // every boundary (last day of a sign, first day of the next)
    ['2001-01-19', 'capricorn'], ['2001-01-20', 'aquarius'], ['2001-02-18', 'aquarius'], ['2001-02-19', 'pisces'],
    ['2001-03-20', 'pisces'], ['2001-03-21', 'aries'], ['2001-04-19', 'aries'], ['2001-04-20', 'taurus'],
    ['2001-05-20', 'taurus'], ['2001-05-21', 'gemini'], ['2001-06-20', 'gemini'], ['2001-06-21', 'cancer'],
    ['2001-07-22', 'cancer'], ['2001-07-23', 'leo'], ['2001-08-22', 'leo'], ['2001-08-23', 'virgo'],
    ['2001-09-22', 'virgo'], ['2001-09-23', 'libra'], ['2001-10-22', 'libra'], ['2001-10-23', 'scorpio'],
    ['2001-11-21', 'scorpio'], ['2001-11-22', 'sagittarius'], ['2001-12-21', 'sagittarius'], ['2001-12-22', 'capricorn'],
    ['2001-01-01', 'capricorn'], ['2001-12-31', 'capricorn'], ['2000-02-29', 'pisces'],
  ])('%s -> %s', (date, sign) => {
    expect(zodiacSign(date)).toBe(sign)
  })

  it('every day of a year maps to one of the 12 signs, each one used', () => {
    const seen = new Set<string>()
    for (let d = new Date('2001-01-01T00:00:00Z'); d.getUTCFullYear() === 2001; d.setUTCDate(d.getUTCDate() + 1)) seen.add(zodiacSign(d.toISOString().slice(0, 10)))
    expect(seen.size).toBe(12)
  })
})
