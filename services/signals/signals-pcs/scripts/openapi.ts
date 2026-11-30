import { writeFileSync } from 'node:fs'
import { buildApp } from '../src/app.ts'
import type { Clients } from '../src/types/clients.ts'

// the spec does not depend on the clients: an empty stub is enough
const app = await buildApp({ clients: {} as Clients })
await app.ready()
const out = new URL('../../../../docs/api/signals-pcs.openapi.json', import.meta.url)
writeFileSync(out, JSON.stringify(app.swagger(), null, 2) + '\n')
console.log('wrote', out.pathname)
