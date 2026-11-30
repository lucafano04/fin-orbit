import type { Analysis } from './analysis.ts'

// Port to sentiment-service
export interface SentimentClient {
  analyze(text: string, reqId: string): Promise<Analysis>
}
