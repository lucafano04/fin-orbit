import pg from 'pg'
import { buildApp } from './app.ts'
import { pgStore } from './pg-store.ts'
import { migrate } from './schema.ts'

const url = process.env.DATABASE_URL
if (!url) throw new Error('DATABASE_URL is required, e.g. postgresql://signals:<password>@postgres:5432/signals')

const pool = new pg.Pool({ connectionString: url })
const app = await buildApp({ logger: true, store: pgStore(pool) })

// without this the process dies when postgres restarts
pool.on('error', (err) => app.log.error(err, 'idle PostgreSQL client error'))

app.addHook('onClose', async () => {
  await pool.end()
})
// node as PID 1 ignores SIGTERM
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => app.close().then(() => process.exit(0)))

await migrate(pool)
await app.listen({ host: '0.0.0.0', port: Number(process.env.PORT ?? 8203) })
