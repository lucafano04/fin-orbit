import { readFileSync } from 'node:fs'
import { expect, it } from 'vitest'
import { BUY_AT, percent, SELL_AT } from '../src/features/signals/score-scale'

it('draws the same hold range the backend uses to decide', () => {
  const source = readFileSync(new URL('../../services/signals/sentiment-service/src/sentiment.ts', import.meta.url), 'utf8')
  const backend = (name: string) => Number(source.match(new RegExp(`const ${name} = ([0-9.-]+)`))?.[1])
  expect([SELL_AT, BUY_AT]).toEqual([backend('SELL_AT'), backend('BUY_AT')])
})

it('places a score on the -1..+1 bar, never outside it', () => {
  expect([-1, 0, SELL_AT, BUY_AT, 1, -3, 3].map(percent)).toEqual([0, 50, 70, 75, 100, 0, 100])
})
