// text -> score -> buy / hold / sell
import vader from 'vader-sentiment'
import type { Analysis } from './types/analysis.ts'
import type { Signal } from './types/signal.ts'

// Daily horoscopes are almost always a bit positive (0.22 to 0.58 in our samples),
// so the thresholds are around those values and not around 0
const BUY_AT = 0.5
const SELL_AT = 0.4

export function analyze(text: string): Analysis {
  // mean over the sentences: the score of the whole text was always above 0.88
  const parts = (text.match(/[^.!?]+[.!?]*/g) ?? []).map((s) => s.trim()).filter(Boolean)
  const sentences = parts.length ? parts : [text]
  const sum = sentences.reduce((acc, s) => acc + vader.SentimentIntensityAnalyzer.polarity_scores(s).compound, 0)
  const score = Math.round((sum / sentences.length) * 10000) / 10000 // -1 (very negative) .. 1 (very positive)
  const signal: Signal = score >= BUY_AT ? 'buy' : score <= SELL_AT ? 'sell' : 'hold'
  return { score, signal }
}
