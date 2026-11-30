import { buildApp } from './app.ts'
import { authClient } from './clients/auth.ts'
import { cacheClient } from './clients/cache.ts'
import { favouritesClient } from './clients/favourites.ts'
import { horoscopeClient } from './clients/horoscope.ts'
import { sentimentClient } from './clients/sentiment.ts'
import { wikidataClient } from './clients/wikidata.ts'
import { loadConfig } from './config.ts'
import { createHttp } from './http.ts'

const cfg = loadConfig()
const http = createHttp()
const app = await buildApp({
  logger: true,
  clients: {
    wikidata: wikidataClient(http, cfg),
    horoscopes: horoscopeClient(http, cfg),
    cache: cacheClient(http, cfg),
    sentiment: sentimentClient(http, cfg),
    favourites: favouritesClient(http, cfg),
    auth: authClient(http, cfg),
  },
})
// as PID 1 in a container Node ignores SIGTERM unless handled
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => app.close().then(() => process.exit(0)))

await app.listen({ host: '0.0.0.0', port: cfg.port })
