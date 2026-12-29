import type { SignalValue } from './signal-value.ts'

// Output of sentiment-service
export interface Analysis {
  score: number
  signal: SignalValue
}
