// Where the signal changes along the -1..+1 score. A copy of the two constants of sentiment-service, which is where it
// is decided: test/score-scale.test.ts fails if they drift apart.
export const SELL_AT = 0.4 // sell up to here
export const BUY_AT = 0.5 // buy from here, hold in between

// where a score sits on the bar, in % of its width
export function percent(score: number): number {
  return Math.min(100, Math.max(0, ((score + 1) / 2) * 100))
}
