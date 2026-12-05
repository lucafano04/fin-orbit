// signals-pcs (Process-Centric layer, Signals area, port 8200). /signals/* is public; /favourites needs a login.
// Orchestrates wikidata-adapter, horoscope-adapter, sentiment-service and signals-data-service (see flow.ts).
//   npm run dev        -> http://localhost:8200 (Swagger UI at /docs; needs the four services, see compose)
//   npm test           -> tests with the four services faked;  npm run typecheck
//   npm run openapi    -> regenerate docs/api/signals-pcs.openapi.json (commit it when the API changes)
//   curl 'localhost:8200/signals/top?limit=5'
//   curl 'localhost:8200/signals/Q312'        (Q312 = Apple)
//   curl -H "Authorization: Bearer $TOKEN" 'localhost:8200/favourites'   (private; TOKEN from auth-service, see /docs "Authorize")
// Env: WIKIDATA_ADAPTER_URL, HOROSCOPE_ADAPTER_URL, DATA_SERVICE_URL, SENTIMENT_SERVICE_URL, AUTH_SERVICE_URL (defaults = compose names).
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { documented, examples } from './examples.ts'
import { createFlow, MAX_FAVOURITES } from './flow.ts'
import type { Clients } from './types/clients.ts'
import type { SkipReason } from './types/skip-reason.ts'

const DISCLAIMER = 'Entertainment only: fictional signals derived from horoscopes, not financial advice.'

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

const companyId = { type: 'string', pattern: '^Q[1-9][0-9]{0,9}$', description: 'Wikidata QID', examples: ['Q312'] } as const
const date = { type: 'string', examples: ['2026-11-30'] } as const
const marketCap = {
  type: 'object',
  required: ['amount', 'currency', 'as_of'],
  properties: { amount: { type: 'number', examples: [5177000000000] }, currency: { type: 'string', enum: ['USD'] }, as_of: date },
} as const

const resultProps = {
  company_id: companyId,
  date: { ...date, description: 'Day the signal is for (UTC)' },
  ceo: {
    type: 'object',
    required: ['id', 'name'],
    properties: { id: { type: 'string', examples: ['Q106028933'] }, name: { type: 'string', nullable: true, examples: ['John Ternus'] } },
  },
  sign: { type: 'string', description: 'Zodiac sign of the CEO', examples: ['taurus'] },
  horoscope_date: { ...date, description: 'Day of the horoscope that was analysed' },
  score: { type: 'number', description: 'Mean VADER sentiment per sentence, -1..1' },
  signal: { type: 'string', enum: ['buy', 'hold', 'sell'] },
  computed_at: { type: 'string', examples: ['2026-11-30T09:12:00.000Z'] },
  cached: { type: 'boolean', description: 'true when it was read from signals-data-service instead of being computed now' },
} as const
const resultRequired = Object.keys(resultProps)

const companySchema = {
  summary: 'Signal of one company for today',
  description:
    'Orchestration: cache -> wikidata-adapter (current CEO and birth date) -> zodiac sign -> cache/horoscope-adapter -> sentiment-service -> cache. ' +
    '404 `not_found`: the QID is not a business on Wikidata. 422 `ceo_not_found` / `birth_date_unknown`: no signal can be built for it. ' +
    '`company_name` and `horoscope_text` (the text that was analysed) can be null. ' +
    'Cold calls take several seconds (Wikidata); cached ones are instant.',
  params: { type: 'object', required: ['company_id'], properties: { company_id: companyId } },
  response: {
    200: {
      type: 'object',
      required: ['disclaimer', ...resultRequired, 'company_name', 'horoscope_text'],
      properties: {
        disclaimer: { type: 'string' },
        ...resultProps,
        company_name: { type: 'string', nullable: true, examples: ['Apple Inc.'] },
        horoscope_text: { type: 'string', nullable: true, description: 'The horoscope that was analysed; null when it is no longer cached' },
      },
    },
    404: errorSchema,
    422: errorSchema,
    502: errorSchema,
  },
} as const

const topSchema = {
  summary: 'Signals of the biggest S&P 500 companies (by Wikidata market cap) for today',
  description:
    'Ranking comes from wikidata-adapter and is an approximation (see its docs: only part of the S&P 500 has a recent USD market cap on Wikidata). ' +
    'Companies whose CEO has no exact birth date cannot get a sign: they are listed in `skipped` and the next ones take their place. ' +
    'Signals are computed in parallel. The first call of the day also fetches the ranking from Wikidata (several seconds, then cached in ' +
    'signals-data-service for the rest of the day); later calls are served from PostgreSQL.',
  querystring: { type: 'object', properties: { limit: { type: 'integer', minimum: 1, maximum: 15, default: 10 } } },
  response: {
    200: {
      type: 'object',
      required: ['disclaimer', 'date', 'ranking_cached', 'items', 'skipped'],
      properties: {
        disclaimer: { type: 'string' },
        date: { ...date, description: 'Day of these signals (UTC)' },
        ranking_cached: { type: 'boolean', description: "true when the day's market-cap ranking came from signals-data-service instead of Wikidata" },
        items: {
          type: 'array',
          description: 'Biggest market cap first',
          items: {
            type: 'object',
            required: [...resultRequired, 'company_name', 'market_cap'],
            properties: { ...resultProps, company_name: { type: 'string', nullable: true, examples: ['Apple Inc.'] }, market_cap: marketCap },
          },
        },
        skipped: {
          type: 'array',
          items: {
            type: 'object',
            required: ['company_id', 'company_name', 'reason'],
            properties: { company_id: companyId, company_name: { type: 'string', nullable: true }, reason: { type: 'string', enum: ['ceo_not_found', 'birth_date_unknown'] } },
          },
        },
      },
    },
    422: errorSchema,
    502: errorSchema,
  },
} as const

const favouriteOut = {
  type: 'object',
  required: ['company_id', 'company_name', 'added_at'],
  properties: { company_id: companyId, company_name: { type: 'string', nullable: true, examples: ['Apple Inc.'] }, added_at: { type: 'string', examples: ['2026-11-30T09:12:00.000Z'] } },
} as const
const favouriteParams = { type: 'object', required: ['company_id'], properties: { company_id: companyId } } as const
const bearer = [{ bearerAuth: [] }]

const listFavouritesSchema = {
  tags: ['favourites'],
  security: bearer,
  summary: "The logged-in user's favourite companies, each with today's signal",
  description:
    'Needs `Authorization: Bearer <jwt>` (from auth-service); the PCS asks auth-service who the caller is and uses the user uuid it answers. ' +
    'Signals of favourites not computed yet are looked up on Wikidata in one batch, not one call each. A favourite whose signal cannot be built ' +
    'right now keeps `signal: null` and a reason (`ceo_not_found`, `birth_date_unknown`, `company_not_found`, `upstream_error`).',
  response: {
    200: {
      type: 'object',
      required: ['disclaimer', 'items'],
      properties: {
        disclaimer: { type: 'string' },
        items: {
          type: 'array',
          description: 'Oldest favourite first',
          items: {
            type: 'object',
            required: [...favouriteOut.required, 'signal', 'unavailable_reason'],
            properties: {
              ...favouriteOut.properties,
              signal: { type: 'object', nullable: true, required: resultRequired, properties: resultProps },
              unavailable_reason: { type: 'string', nullable: true, enum: ['company_not_found', 'ceo_not_found', 'birth_date_unknown', 'upstream_error', null] },
            },
          },
        },
      },
    },
    401: errorSchema,
    502: errorSchema,
  },
} as const

const addFavouriteSchema = {
  tags: ['favourites'],
  security: bearer,
  summary: 'Add a company to the favourites of the logged-in user',
  description:
    `Idempotent, always 200: adding a company twice keeps the original \`added_at\`. A new company is checked on Wikidata (404 \`not_found\` if it is not a business) ` +
    `and stored with its name. At most ${MAX_FAVOURITES} favourites per user (409 \`favourites_limit_reached\`).`,
  params: favouriteParams,
  response: { 200: favouriteOut, 401: errorSchema, 404: errorSchema, 409: errorSchema, 422: errorSchema, 502: errorSchema },
} as const

const removeFavouriteSchema = {
  tags: ['favourites'],
  security: bearer,
  summary: 'Remove a company from the favourites of the logged-in user',
  description: 'Idempotent: 204 whether or not it was there.',
  params: favouriteParams,
  response: { 204: { type: 'null' }, 401: errorSchema, 422: errorSchema, 502: errorSchema },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 401: 'unauthorized', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large', 502: 'upstream_error' }
const UNAVAILABLE: Record<Exclude<SkipReason, 'company_not_found'>, string> = {
  ceo_not_found: 'Wikidata has no current CEO for this company',
  birth_date_unknown: 'the CEO has no exact birth date on Wikidata, so there is no zodiac sign',
}

export async function buildApp(opts: { logger?: boolean; clients: Clients; now?: () => Date }) {
  const app = Fastify({ logger: opts.logger ?? false, requestIdHeader: 'x-request-id', genReqId: () => randomUUID(), ajv: { customOptions: { keywords: ['example'] } } })
  const flow = createFlow(opts.clients, opts.now ?? (() => new Date()), { warn: (obj, msg) => app.log.warn(obj as object, msg) })

  await app.register(swagger, {
    openapi: {
      info: { title: 'signals-pcs', version: '0.1.0', description: 'Process-Centric service of the Signals area: company -> CEO -> horoscope -> sentiment -> fictional buy/hold/sell signal. Not financial advice.' },
      components: { securitySchemes: { bearerAuth: { type: 'http', scheme: 'bearer', bearerFormat: 'JWT', description: 'JWT issued by auth-service (POST /api/auth/telegram)' } } },
    },
  })
  await app.register(swaggerUi, { routePrefix: '/docs' })

  app.addHook('onSend', async (req, reply) => {
    reply.header('X-Request-Id', req.id)
  })

  const envelope = (reqId: string, code: string, message: string) => ({ error: { code, message, request_id: reqId } })

  app.setErrorHandler((err: Error & { validation?: unknown; statusCode?: number }, req, reply) => {
    const status = err.validation ? 422 : (err.statusCode ?? 500)
    const code = err.validation ? 'validation_error' : status >= 500 && status !== 502 ? 'internal_error' : (HTTP_CODES[status] ?? 'http_error')
    if (status >= 500) req.log.error(err)
    // 502 messages are ours ("wikidata-adapter timed out"), never a raw upstream body; other 5xx stay opaque
    return reply.status(status).send(envelope(req.id, code, status >= 500 && status !== 502 ? 'internal error' : err.message))
  })
  app.setNotFoundHandler((req, reply) => reply.status(404).send(envelope(req.id, 'not_found', 'route not found')))

  app.get('/health', { schema: { hide: true } }, async () => ({ status: 'ok' }))
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger())

  app.get<{ Querystring: { limit: number } }>('/signals/top', { schema: documented(topSchema, examples.top) }, async (req) => ({ disclaimer: DISCLAIMER, ...(await flow.top(req.query.limit, req.id)) }))

  app.get<{ Params: { company_id: string } }>('/signals/:company_id', { schema: documented(companySchema, examples.company) }, async (req, reply) => {
    const out = await flow.forCompany(req.params.company_id, req.id)
    if (out.ok) return { disclaimer: DISCLAIMER, ...out.result }
    if (out.reason === 'company_not_found') return reply.status(404).send(envelope(req.id, 'not_found', 'company not found on Wikidata (or not a business)'))
    return reply.status(422).send(envelope(req.id, out.reason, UNAVAILABLE[out.reason]))
  })

  // Private routes. The caller is identified by asking auth-service (GET /me with the caller's own Authorization header)
  // BEFORE anything else (onRequest): a bad token is a 401 even when the parameters are also wrong, and the user uuid
  // that auth-service answers is the only identity used: it is never read from the path, query or body.
  await app.register(async (priv) => {
    priv.decorateRequest('user', null)
    priv.addHook('onRequest', async (req, reply) => {
      const user = await opts.clients.auth.identify(req.headers.authorization, req.id)
      if (!user) return reply.status(401).header('WWW-Authenticate', 'Bearer').send(envelope(req.id, 'unauthorized', 'missing or invalid session'))
      req.user = user
    })

    priv.get('/favourites', { schema: documented(listFavouritesSchema, examples.listFavourites) }, async (req) => ({ disclaimer: DISCLAIMER, items: await flow.listFavourites(req.user!.id, req.id) }))

    priv.put<{ Params: { company_id: string } }>('/favourites/:company_id', { schema: documented(addFavouriteSchema, examples.addFavourite) }, async (req, reply) => {
      const out = await flow.addFavourite(req.user!.id, req.params.company_id, req.id)
      if (out.ok) return out.favourite
      if (out.reason === 'company_not_found') return reply.status(404).send(envelope(req.id, 'not_found', 'company not found on Wikidata (or not a business)'))
      return reply.status(409).send(envelope(req.id, 'favourites_limit_reached', `at most ${MAX_FAVOURITES} favourites per user`))
    })

    priv.delete<{ Params: { company_id: string } }>('/favourites/:company_id', { schema: documented(removeFavouriteSchema, examples.removeFavourite) }, async (req, reply) => {
      await flow.removeFavourite(req.user!.id, req.params.company_id, req.id)
      return reply.status(204).send()
    })
  })

  return app
}
