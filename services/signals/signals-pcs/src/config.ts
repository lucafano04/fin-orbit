// URLs default to the compose service names; timeouts are above the timeouts of the services themselves
// (wikidata-adapter spends at most 22 s per Wikidata query, retries included, and /companies/top makes two).
export function loadConfig(env: Record<string, string | undefined> = process.env) {
  return {
    port: Number(env.PORT ?? 8200),
    wikidataUrl: env.WIKIDATA_ADAPTER_URL ?? 'http://wikidata-adapter:8201',
    horoscopeUrl: env.HOROSCOPE_ADAPTER_URL ?? 'http://horoscope-adapter:8202',
    dataUrl: env.DATA_SERVICE_URL ?? 'http://signals-data-service:8203',
    sentimentUrl: env.SENTIMENT_SERVICE_URL ?? 'http://sentiment-service:8204',
    authUrl: env.AUTH_SERVICE_URL ?? 'http://auth-service:8001',
    timeouts: { wikidata: 25_000, wikidataTop: 50_000, horoscope: 12_000, data: 5_000, sentiment: 5_000, auth: 5_000 },
  }
}
export type Config = ReturnType<typeof loadConfig>
