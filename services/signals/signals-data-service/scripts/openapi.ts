import { writeFileSync } from 'node:fs'
import { buildApp } from '../src/app.ts'
import type { Store } from '../src/types/store.ts'

// the spec does not depend on the store: any stub will do
const store = { ping: async () => {}, getHoroscope: async () => null, putHoroscope: async () => null, getSignal: async () => null, putSignal: async () => null, getTop: async () => null, putTop: async () => null, listFavourites: async () => [], putFavourite: async () => null, deleteFavourite: async () => {} } as unknown as Store
const app = await buildApp({ store })
await app.ready()
const out = new URL('../../../../docs/api/signals-data-service.openapi.json', import.meta.url)
writeFileSync(out, JSON.stringify(app.swagger(), null, 2) + '\n')
console.log('wrote', out.pathname)
