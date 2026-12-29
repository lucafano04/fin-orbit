// same thresholds as sentiment-service, a test checks that they match
export const SELL_AT = 0.4 // sell up to here
export const BUY_AT = 0.5 // buy from here, hold in between

// position on the bar in %
export function percent(score: number): number {
  return Math.min(100, Math.max(0, ((score + 1) / 2) * 100))
}
