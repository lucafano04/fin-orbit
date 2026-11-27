// Pure business logic: text -> sentiment score -> buy / hold / sell. No I/O, no state.
import vader from 'vader-sentiment'

export type Signal = 'buy' | 'hold' | 'sell'
export interface Analysis {
  score: number
  signal: Signal
}

// Calibrated on freehoroscopeapi.com (12 daily 2026-11-27 + 12 weekly 2026-11-23): per-sentence scores range
// 0.22..0.58, quartiles 0.39 / 0.45 / 0.53. Round numbers near the outer quartiles: ~1/3 buy, ~1/4 sell, rest hold.
// These texts are always mildly positive, so thresholds are relative to this source, not "absolute" sentiment.
// ponytail: calibrated on one day + one week of one source; no history is available from the API. Recalibrate
// (these two constants are the only knob) if the source changes or signals start to cluster on one value.
const BUY_AT = 0.5
const SELL_AT = 0.4

export function analyze(text: string): Analysis {
  // Mean of per-sentence VADER compounds, NOT the compound of the whole text: on paragraph-length horoscopes the
  // whole-text compound saturates (all 24 real samples fell in 0.885..0.99) and cannot tell them apart.
  const parts = (text.match(/[^.!?]+[.!?]*/g) ?? []).map((s) => s.trim()).filter(Boolean)
  const sentences = parts.length ? parts : [text]
  const sum = sentences.reduce((acc, s) => acc + vader.SentimentIntensityAnalyzer.polarity_scores(s).compound, 0)
  const score = Math.round((sum / sentences.length) * 10000) / 10000 // -1 (very negative) .. 1 (very positive)
  const signal: Signal = score >= BUY_AT ? 'buy' : score <= SELL_AT ? 'sell' : 'hold'
  return { score, signal }
}
