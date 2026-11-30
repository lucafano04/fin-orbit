import type { AuthClient } from './auth-client.ts'
import type { CacheClient } from './cache-client.ts'
import type { FavouritesClient } from './favourites-client.ts'
import type { HoroscopeClient } from './horoscope-client.ts'
import type { SentimentClient } from './sentiment-client.ts'
import type { WikidataClient } from './wikidata-client.ts'

// The services this PCS orchestrates
export interface Clients {
  wikidata: WikidataClient
  horoscopes: HoroscopeClient
  cache: CacheClient
  sentiment: SentimentClient
  favourites: FavouritesClient
  auth: AuthClient
}
