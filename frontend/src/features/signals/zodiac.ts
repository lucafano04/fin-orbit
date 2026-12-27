// The zodiac wheel: the twelve signs (in the order horoscope-adapter names them), their symbols, and where things sit.
import type { SignalValue } from './types/signal-value'

// stroked paths in a 24x24 box
export const GLYPHS: Record<string, string> = {
  aries: 'M12 21V9M12 9C12 5 10 3 7.5 3S4 5 4 7s1 3 2.5 3M12 9c0-4 2-6 4.5-6S20 5 20 7s-1 3-2.5 3',
  taurus: 'M6.5 15.5a5.5 5.5 0 1 0 11 0a5.5 5.5 0 1 0-11 0M5 3c1 5 3.5 7 7 7s6-2 7-7',
  gemini: 'M5 3c4 2.5 10 2.5 14 0M5 21c4-2.5 10-2.5 14 0M9 4.7v14.6M15 4.7v14.6',
  cancer: 'M4 9C6 6 10 4.5 14 4.5c3 0 5 .7 6.5 2M4 9.5a3 3 0 1 0 6 0a3 3 0 1 0-6 0M20 15c-2 3-6 4.5-10 4.5c-3 0-5-.7-6.5-2M14 14.5a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
  leo: 'M4 15a3 3 0 1 0 6 0a3 3 0 1 0-6 0M9.6 13.5C9 11 7 9.5 7 7a5 5 0 0 1 10 0c0 4-3.5 7.5-3.5 11.5c0 3 4 3.5 5.5 1',
  virgo: 'M2.5 5C4 5 5 6 5 7.5V18M5 8c0-2 1-3 2.5-3S10 6 10 8v10M10 8c0-2 1-3 2.5-3S15 6 15 8v9c0 2.5 1.5 4 4 4.5M15 10c1-1.5 5-2 5 1.5c0 4-4 7-8 9',
  libra: 'M4 20.5h16M4 16h5.2a5.5 5.5 0 1 1 5.6 0H20',
  scorpio: 'M2.5 5C4 5 5 6 5 7.5V18M5 8c0-2 1-3 2.5-3S10 6 10 8v10M10 8c0-2 1-3 2.5-3S15 6 15 8v9c0 2 1 3 2.5 3H21M18.8 17.5L21.3 20l-2.5 2.5',
  sagittarius: 'M4 20L20 4M12 4h8v8M6 11l7 7',
  capricorn: 'M3 5c2 0 3 1.5 3 4v7M6 9c0-2.5 1.5-4 3.5-4S13 6.5 13 9v7.5c0 2.5-1.5 4.5-4 4.5M13 16a3.5 3.5 0 1 1 3.5 3.5c-2 0-3.5-1.5-3.5-3.5',
  aquarius: 'M3 10l3.5-3L10 10l3.5-3L17 10l3.5-3M3 17l3.5-3L10 17l3.5-3L17 17l3.5-3',
  pisces: 'M6 3c4 5.5 4 12.5 0 18M18 3c-4 5.5-4 12.5 0 18M4 12h16',
}
export const SIGNS = Object.keys(GLYPHS)

export interface Marker {
  id: string
  sign: string
  signal: SignalValue
  label?: string // a rank: short enough for the tile
  title: string
}

export const TILE = 13 // radius of a marker

// the middle of a sign, in degrees: Aries starts on the left and the signs run anticlockwise, as on a birth chart
export const middle = (index: number) => 180 - (index * 30 + 15)

export function polar(radius: number, degrees: number): { x: number; y: number } {
  const angle = (degrees * Math.PI) / 180
  return { x: radius * Math.cos(angle), y: radius * Math.sin(angle) }
}

// ponytail: four companies fit in a sign, a fifth covers the fourth; make the tiles smaller if the ranking ever needs it
const SLOTS = [{ r: 114, turn: 7.5 }, { r: 114, turn: -7.5 }, { r: 85, turn: 0 }, { r: 58, turn: 0 }] as const

export function place<T extends { sign: string }>(markers: T[]): (T & { x: number; y: number })[] {
  return markers
    .filter((marker) => SIGNS.includes(marker.sign))
    .map((marker) => {
      const together = markers.filter((other) => other.sign === marker.sign)
      const slot = SLOTS[Math.min(together.indexOf(marker), SLOTS.length - 1)] ?? SLOTS[0]
      return { ...marker, ...polar(slot.r, middle(SIGNS.indexOf(marker.sign)) + (together.length === 1 ? 0 : slot.turn)) }
    })
}
