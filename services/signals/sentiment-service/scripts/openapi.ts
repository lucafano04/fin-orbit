import { writeFileSync } from 'node:fs'
import { buildApp } from '../src/app.ts'

const app = await buildApp()
await app.ready()
const out = new URL('../../../../docs/api/sentiment-service.openapi.json', import.meta.url)
writeFileSync(out, JSON.stringify(app.swagger(), null, 2) + '\n')
console.log('wrote', out.pathname)
