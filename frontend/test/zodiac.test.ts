import { expect, it } from 'vitest'
import { middle, place, SIGNS, TILE } from '../src/features/signals/zodiac'
import { SIGNS as SERVED } from '../../services/signals/horoscope-adapter/src/signs'

it('knows the signs horoscope-adapter serves, in the same order', () => {
  expect(SIGNS).toEqual([...SERVED])
})

it('puts every company inside its own sign', () => {
  for (const [index, sign] of SIGNS.entries()) {
    for (const { x, y } of place(Array.from({ length: 4 }, () => ({ sign })))) {
      const off = ((((Math.atan2(y, x) * 180) / Math.PI - middle(index)) % 360) + 540) % 360 - 180
      expect(Math.abs(off)).toBeLessThan(15)
    }
  }
})

it('keeps the tiles apart, four in each sign', () => {
  const tiles = place(SIGNS.flatMap((sign) => Array.from({ length: 4 }, () => ({ sign }))))
  for (const [i, a] of tiles.entries()) {
    for (const b of tiles.slice(i + 1)) expect(Math.hypot(a.x - b.x, a.y - b.y)).toBeGreaterThan(2 * TILE)
  }
})

it('leaves out a sign it does not know', () => {
  expect(place([{ sign: 'ophiuchus' }])).toEqual([])
})
