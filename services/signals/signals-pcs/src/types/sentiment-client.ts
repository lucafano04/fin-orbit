import type { Analysis } from './analysis.ts'

export interface SentimentClient {
  analyze(text: string, reqId: string): Promise<Analysis>
}
