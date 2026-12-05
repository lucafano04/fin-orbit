// signals-data-service (Data layer, Signals area, port 8203): PostgreSQL cache of the horoscope of each sign
// of the final signal of each company and of the market-cap ranking, one entry per day, plus the favourite companies
// of each user (their own data, keyed by the user uuid). It never calls external APIs: the PCS decides
// on a miss (GET -> 404), fetches through the adapters, then stores (PUT). Not exposed by nginx.
//   npm run dev        -> http://localhost:8203 (needs DATABASE_URL, e.g. postgresql://signals:<pw>@localhost:5432/signals)
//   npm test           -> API tests on an in-memory store; set TEST_DATABASE_URL to also test the real SQL
//   npm run openapi    -> regenerate docs/api/signals-data-service.openapi.json (commit it when the API changes)
//   curl -X PUT localhost:8203/horoscopes/aries/2026-11-27 -H 'Content-Type: application/json' -d '{"text":"A busy day."}'
//   curl localhost:8203/horoscopes/aries/2026-11-27
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { documented, examples } from './examples.ts'
import { SIGNS } from './signs.ts'
import type { Sign } from './types/sign.ts'
import type { SignalInput } from './types/signal-input.ts'
import type { Store } from './types/store.ts'
import type { TopCompany } from './types/top-company.ts'

const errorSchema = {
  type: 'object',
  required: ['error'],
  properties: {
    error: {
      type: 'object',
      required: ['code', 'message', 'request_id'],
      properties: { code: { type: 'string' }, message: { type: 'string' }, request_id: { type: 'string' } },
    },
  },
} as const

const sign = { type: 'string', enum: [...SIGNS], examples: ['aries'] } as const
const date = { type: 'string', format: 'date', examples: ['2026-11-27'] } as const
const companyId = { type: 'string', pattern: '^Q[1-9][0-9]{0,9}$', description: 'Wikidata QID', examples: ['Q312'] } as const
const timestamp = { type: 'string', examples: ['2026-11-27T10:00:00.000Z'] } as const

const horoscopeParams = { type: 'object', required: ['sign', 'date'], properties: { sign, date } } as const
const signalParams = { type: 'object', required: ['company_id', 'date'], properties: { company_id: companyId, date } } as const

const horoscopeOut = {
  type: 'object',
  required: ['sign', 'date', 'text', 'fetched_at'],
  properties: { sign, date, text: { type: 'string' }, fetched_at: timestamp },
} as const

const signalFields = {
  ceo_id: { type: 'string', pattern: '^Q[1-9][0-9]{0,9}$', description: 'Wikidata QID of the CEO' },
  ceo_name: { type: 'string', nullable: true, maxLength: 200 },
  company_name: { type: 'string', nullable: true, maxLength: 200 },
  sign,
  horoscope_date: { ...date, description: 'Day of the horoscope that was analysed' },
  score: { type: 'number', minimum: -1, maximum: 1 },
  signal: { type: 'string', enum: ['buy', 'hold', 'sell'] },
} as const

const signalOut = {
  type: 'object',
  required: ['company_id', 'date', ...Object.keys(signalFields), 'computed_at'],
  properties: { company_id: companyId, date, ...signalFields, computed_at: timestamp },
} as const

const getHoroscopeSchema = {
  summary: 'Cached horoscope of a sign for a day',
  description: '404 `not_found` on a cache miss: the PCS then asks the horoscope-adapter and stores the result with PUT.',
  params: horoscopeParams,
  response: { 200: horoscopeOut, 404: errorSchema, 422: errorSchema },
} as const

const putHoroscopeSchema = {
  summary: 'Store (or overwrite) the horoscope of a sign for a day',
  description: 'Idempotent upsert, always 200. `date` is the day the source dated the text with.',
  params: horoscopeParams,
  body: { type: 'object', required: ['text'], properties: { text: { type: 'string', minLength: 1, maxLength: 20000, pattern: '\\S' } } },
  response: { 200: horoscopeOut, 422: errorSchema },
} as const

const getSignalSchema = {
  summary: 'Cached final signal of a company for a day',
  description: '404 `not_found` on a cache miss: the PCS then computes the signal and stores it with PUT.',
  params: signalParams,
  response: { 200: signalOut, 404: errorSchema, 422: errorSchema },
} as const

const putSignalSchema = {
  summary: 'Store (or overwrite) the final signal of a company for a day',
  description: 'Idempotent upsert, always 200.',
  params: signalParams,
  body: { type: 'object', required: Object.keys(signalFields).filter((k) => k !== 'ceo_name' && k !== 'company_name'), properties: signalFields },
  response: { 200: signalOut, 422: errorSchema },
} as const

const topItem = {
  type: 'object',
  required: ['id', 'name', 'ceo', 'market_cap'],
  properties: {
    id: companyId,
    name: { type: 'string', nullable: true, maxLength: 200 },
    ceo: {
      type: 'object',
      nullable: true,
      required: ['id', 'name', 'birth_date', 'birth_date_precision'],
      properties: {
        id: { type: 'string', pattern: '^Q[1-9][0-9]{0,9}$' },
        name: { type: 'string', nullable: true, maxLength: 200 },
        birth_date: { type: 'string', format: 'date', nullable: true },
        birth_date_precision: { type: 'string', nullable: true, enum: ['day', 'month', 'year', null] },
      },
    },
    market_cap: {
      type: 'object',
      required: ['amount', 'currency', 'as_of'],
      properties: { amount: { type: 'number', minimum: 0, examples: [5177000000000] }, currency: { type: 'string', enum: ['USD'] }, as_of: date },
    },
  },
} as const

const topParams = { type: 'object', required: ['date'], properties: { date } } as const
const topOut = {
  type: 'object',
  required: ['date', 'items', 'fetched_at'],
  properties: { date, items: { type: 'array', description: 'Biggest market cap first', items: topItem }, fetched_at: timestamp },
} as const

const getTopSchema = {
  summary: 'Cached market-cap ranking of a day',
  description: '404 `not_found` on a miss: the PCS then asks wikidata-adapter (several seconds) and stores the answer with PUT.',
  params: topParams,
  response: { 200: topOut, 404: errorSchema, 422: errorSchema },
} as const

const putTopSchema = {
  summary: 'Store (or overwrite) the market-cap ranking of a day',
  description: 'Idempotent upsert, always 200. An empty ranking is refused (422): there is nothing worth caching.',
  params: topParams,
  body: { type: 'object', required: ['items'], properties: { items: { type: 'array', minItems: 1, maxItems: 50, items: topItem } } },
  response: { 200: topOut, 422: errorSchema },
} as const

const userId = { type: 'string', format: 'uuid', description: 'User uuid given by auth-service', examples: ['550e8400-e29b-41d4-a716-446655440000'] } as const
const favouriteOut = {
  type: 'object',
  required: ['company_id', 'company_name', 'added_at'],
  properties: { company_id: companyId, company_name: { type: 'string', nullable: true, examples: ['Apple Inc.'] }, added_at: timestamp },
} as const
const favouriteParams = { type: 'object', required: ['user_id', 'company_id'], properties: { user_id: userId, company_id: companyId } } as const

const listFavouritesSchema = {
  summary: "A user's favourite companies, oldest first",
  description: 'Internal: the PCS passes the uuid it got from auth-service. Never routed by nginx.',
  params: { type: 'object', required: ['user_id'], properties: { user_id: userId } },
  response: { 200: { type: 'object', required: ['items'], properties: { items: { type: 'array', items: favouriteOut } } }, 422: errorSchema },
} as const

const putFavouriteSchema = {
  summary: 'Add a company to the favourites of a user',
  description: 'Idempotent upsert, always 200: adding twice keeps the original `added_at` and refreshes the name.',
  params: favouriteParams,
  body: { type: 'object', properties: { company_name: { type: 'string', nullable: true, maxLength: 200 } } },
  response: { 200: favouriteOut, 422: errorSchema },
} as const

const deleteFavouriteSchema = {
  summary: 'Remove a company from the favourites of a user',
  description: 'Idempotent: 204 whether or not it was there.',
  params: favouriteParams,
  response: { 204: { type: 'null' }, 422: errorSchema },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large' }

export async function buildApp(opts: { logger?: boolean; store: Store }) {
  const { store } = opts
  const app = Fastify({ logger: opts.logger ?? false, requestIdHeader: 'x-request-id', genReqId: () => randomUUID(), ajv: { customOptions: { keywords: ['example'] } } })

  await app.register(swagger, {
    openapi: { info: { title: 'signals-data-service', version: '0.1.0', description: 'Data service of the Signals area: PostgreSQL cache of horoscopes and final signals.' } },
  })
  await app.register(swaggerUi, { routePrefix: '/docs' })

  app.addHook('onSend', async (req, reply) => {
    reply.header('X-Request-Id', req.id)
  })

  const envelope = (reqId: string, code: string, message: string) => ({ error: { code, message, request_id: reqId } })

  app.setErrorHandler((err: Error & { validation?: unknown; statusCode?: number }, req, reply) => {
    const status = err.validation ? 422 : (err.statusCode ?? 500)
    const code = err.validation ? 'validation_error' : status >= 500 ? 'internal_error' : (HTTP_CODES[status] ?? 'http_error')
    if (status >= 500) req.log.error(err)
    return reply.status(status).send(envelope(req.id, code, status >= 500 ? 'internal error' : err.message))
  })
  app.setNotFoundHandler((req, reply) => reply.status(404).send(envelope(req.id, 'not_found', 'route not found')))

  // healthy = the database answers
  app.get('/health', { schema: { hide: true } }, async (req, reply) => {
    try {
      await store.ping()
      return { status: 'ok' }
    } catch (err) {
      req.log.error(err)
      return reply.status(503).send({ status: 'unavailable' })
    }
  })
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger())

  app.get<{ Params: { sign: Sign; date: string } }>('/horoscopes/:sign/:date', { schema: documented(getHoroscopeSchema, examples.getHoroscope) }, async (req, reply) => {
    const hit = await store.getHoroscope(req.params.sign, req.params.date)
    return hit ?? reply.status(404).send(envelope(req.id, 'not_found', 'horoscope not cached'))
  })
  app.put<{ Params: { sign: Sign; date: string }; Body: { text: string } }>('/horoscopes/:sign/:date', { schema: documented(putHoroscopeSchema, examples.putHoroscope) }, async (req) =>
    store.putHoroscope(req.params.sign, req.params.date, req.body.text),
  )

  app.get<{ Params: { company_id: string; date: string } }>('/signals/:company_id/:date', { schema: documented(getSignalSchema, examples.getSignal) }, async (req, reply) => {
    const hit = await store.getSignal(req.params.company_id, req.params.date)
    return hit ?? reply.status(404).send(envelope(req.id, 'not_found', 'signal not cached'))
  })
  app.put<{ Params: { company_id: string; date: string }; Body: SignalInput }>('/signals/:company_id/:date', { schema: documented(putSignalSchema, examples.putSignal) }, async (req) =>
    store.putSignal(req.params.company_id, req.params.date, { ...req.body, ceo_name: req.body.ceo_name ?? null, company_name: req.body.company_name ?? null }),
  )

  app.get<{ Params: { date: string } }>('/top-companies/:date', { schema: documented(getTopSchema, examples.getTop) }, async (req, reply) => {
    const hit = await store.getTop(req.params.date)
    return hit ?? reply.status(404).send(envelope(req.id, 'not_found', 'ranking not cached'))
  })
  app.put<{ Params: { date: string }; Body: { items: TopCompany[] } }>('/top-companies/:date', { schema: documented(putTopSchema, examples.putTop) }, async (req) =>
    store.putTop(req.params.date, req.body.items),
  )

  app.get<{ Params: { user_id: string } }>('/users/:user_id/favourites', { schema: documented(listFavouritesSchema, examples.listFavourites) }, async (req) => ({
    items: await store.listFavourites(req.params.user_id),
  }))
  app.put<{ Params: { user_id: string; company_id: string }; Body: { company_name?: string | null } }>(
    '/users/:user_id/favourites/:company_id',
    { schema: documented(putFavouriteSchema, examples.putFavourite) },
    async (req) => store.putFavourite(req.params.user_id, req.params.company_id, req.body?.company_name ?? null),
  )
  app.delete<{ Params: { user_id: string; company_id: string } }>('/users/:user_id/favourites/:company_id', { schema: documented(deleteFavouriteSchema, examples.deleteFavourite) }, async (req, reply) => {
    await store.deleteFavourite(req.params.user_id, req.params.company_id)
    return reply.status(204).send()
  })

  return app
}
