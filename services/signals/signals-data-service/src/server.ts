import pg from 'pg'
import { buildApp } from './app.ts'
import { pgStore } from './pg-store.ts'
import { migrate } from './schema.ts'

const url = process.env.DATABASE_URL
if (!url) throw new Error('DATABASE_URL is required, e.g. postgresql://signals:<password>@postgres:5432/signals')

const pool = new pg.Pool({ connectionString: url })
const app = await buildApp({ logger: true, store: pgStore(pool) })

// Without this listener an idle connection lost when PostgreSQL restarts (57P01) is an unhandled 'error' event
// that kills the process. The pool drops the dead client and reconnects on the next query; /health shows 503 meanwhile.
pool.on('error', (err) => app.log.error(err, 'idle PostgreSQL client error'))

app.addHook('onClose', async () => {
  await pool.end()
})
// as PID 1 in a container Node ignores SIGTERM unless handled: close the pool and stop at once
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => app.close().then(() => process.exit(0)))

await migrate(pool)
await app.listen({ host: '0.0.0.0', port: Number(process.env.PORT ?? 8203) })
