import { buildApp } from './app.ts'

const app = await buildApp({ logger: true })
await app.listen({ host: '0.0.0.0', port: Number(process.env.PORT ?? 8201) })
