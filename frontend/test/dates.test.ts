import { afterEach, expect, it } from 'vitest'
import { dayOrToday, formatDate } from '../src/dates'

const IT_4_DEC = /^0?4\/12\/2026$/ // some ICU versions pad the day
const zone = process.env.TZ
afterEach(() => {
  if (zone === undefined) delete process.env.TZ
  else process.env.TZ = zone
})

it('writes a day the way the locale does, and it stays that day west of Greenwich', () => {
  process.env.TZ = 'America/Los_Angeles'
  expect(formatDate('2026-12-04', 'it-IT')).toMatch(IT_4_DEC)
  expect(formatDate('2026-12-04', 'en-US')).toBe('12/4/2026')
})

it('writes a moment as the day it is for the person reading', () => {
  process.env.TZ = 'Europe/Rome'
  expect(formatDate('2026-12-04T23:30:00Z', 'en-US')).toBe('12/5/2026')
})

it('says today only for the browser’s own today', () => {
  const now = new Date(2026, 11, 4, 23, 0)
  expect([dayOrToday('2026-12-04', now, 'en-US'), dayOrToday('2026-12-03', now, 'en-US')]).toEqual(['today', '12/3/2026'])
})

it('shows what it was given rather than "Invalid Date"', () => {
  expect(formatDate('soon', 'it-IT')).toBe('soon')
})
