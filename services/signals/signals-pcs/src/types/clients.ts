import type { CacheClient } from './cache-client.ts'
import type { HoroscopeClient } from './horoscope-client.ts'
import type { SentimentClient } from './sentiment-client.ts'
import type { WikidataClient } from './wikidata-client.ts'

// The four services this PCS orchestrates
export interface Clients {
  wikidata: WikidataClient
  horoscopes: HoroscopeClient
  cache: CacheClient
  sentiment: SentimentClient
}
