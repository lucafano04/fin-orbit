import type { Config } from '../config.ts'
import type { Analysis } from '../types/analysis.ts'
import type { HttpCall } from '../types/http-call.ts'
import type { SentimentClient } from '../types/sentiment-client.ts'

export function sentimentClient(http: HttpCall, cfg: Config): SentimentClient {
  return {
    async analyze(text, reqId) {
      return (await http<Analysis>('sentiment-service', `${cfg.sentimentUrl}/analyze`, { method: 'POST', body: { text }, reqId, timeoutMs: cfg.timeouts.sentiment }))!
    },
  }
}
