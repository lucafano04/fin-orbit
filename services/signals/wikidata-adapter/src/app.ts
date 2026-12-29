// wikidata-adapter (Adapter layer, Signals area, port 8201).
//   npm run dev        -> http://localhost:8201 (Swagger UI at /docs, spec at /openapi.json)
//   npm test           -> unit + API tests (Wikidata is stubbed);  npm run typecheck
//   npm run openapi    -> regenerate docs/api/wikidata-adapter.openapi.json (commit it when the API changes)
//   curl 'localhost:8201/companies?ids=Q312,Q2283'      (Q312 = Apple, Q2283 = Microsoft; the query takes a few seconds)
//   curl 'localhost:8201/companies/top?limit=10'        (S&P 500 by Wikidata market cap, with CEO; 2 queries)
// Env: WIKIDATA_USER_AGENT (Wikimedia asks for a descriptive UA, ideally with contact info), WIKIDATA_TIMEOUT_MS (per attempt, default 20000). 429/502/503/504 are retried at most twice within 22 s in total.
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { documented, examples } from './examples.ts'
import { sparqlClient, buildQuery, buildTopQuery, pickMarketCaps, toCompanies } from './wikidata.ts'
import type { RunQuery } from './types/run-query.ts'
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

const ceoSchema = {
  type: 'object',
  nullable: true,
  description: 'Current CEO, null when Wikidata has none',
  required: ['id', 'name', 'birth_date', 'birth_date_precision'],
  properties: {
    id: { type: 'string', examples: ['Q265852'] },
    name: { type: 'string', nullable: true, description: 'null when the CEO has no label in the languages we ask for' },
    birth_date: { type: 'string', nullable: true, description: 'YYYY-MM-DD, only when the exact day is known and unambiguous (needed for the zodiac sign)' },
    birth_date_precision: { type: 'string', nullable: true, enum: ['day', 'month', 'year', null] },
  },
} as const

const companyProps = { id: { type: 'string', examples: ['Q312'] }, name: { type: 'string', nullable: true, examples: ['Apple Inc.'] }, ceo: ceoSchema } as const

const listSchema = {
  summary: 'Companies (by Wikidata QID) with their current CEO and the CEO birth date',
  description: 'Ids that are not a business on Wikidata are omitted. Order follows `ids`.',
  querystring: {
    type: 'object',
    required: ['ids'],
    properties: {
      ids: { type: 'string', pattern: '^Q[1-9][0-9]{0,9}(,Q[1-9][0-9]{0,9}){0,24}$', description: 'Comma-separated QIDs, max 25', examples: ['Q312,Q2283'] },
    },
  },
  response: {
    200: { type: 'object', required: ['items'], properties: { items: { type: 'array', items: { type: 'object', required: ['id', 'name', 'ceo'], properties: companyProps } } } },
    422: errorSchema,
    502: errorSchema,
  },
} as const

const topSchema = {
  summary: 'Top S&P 500 companies by market cap according to Wikidata, with current CEO and birth date',
  description:
    'Approximation: only about 100 S&P 500 members have a USD market cap on Wikidata, and some are stale. ' +
    'For each company the preferred (else most recent) measurement taken within `max_age_days` is used; each item carries its `as_of` date. ' +
    'Companies without a recent measurement are not ranked, so a large company with stale data can be missing. Takes a few seconds (two Wikidata queries).',
  querystring: {
    type: 'object',
    properties: {
      limit: { type: 'integer', minimum: 1, maximum: 50, default: 10 },
      max_age_days: { type: 'integer', minimum: 1, maximum: 3650, default: 365, description: 'Ignore market caps measured earlier than this many days ago' },
    },
  },
  response: {
    200: {
      type: 'object',
      required: ['items'],
      properties: {
        items: {
          type: 'array',
          description: 'Biggest first',
          items: {
            type: 'object',
            required: ['id', 'name', 'ceo', 'market_cap'],
            properties: {
              ...companyProps,
              market_cap: {
                type: 'object',
                required: ['amount', 'currency', 'as_of'],
                properties: { amount: { type: 'number', examples: [5177000000000] }, currency: { type: 'string', enum: ['USD'] }, as_of: { type: 'string', examples: ['2026-11-14'] } },
              },
            },
          },
        },
      },
    },
    422: errorSchema,
    502: errorSchema,
  },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large', 502: 'upstream_error' }

export async function buildApp(opts: { logger?: boolean; runQuery?: RunQuery; now?: () => Date } = {}) {
  const now = opts.now ?? (() => new Date())
  const runQuery =
    opts.runQuery ?? sparqlClient({ userAgent: process.env.WIKIDATA_USER_AGENT, timeoutMs: Number(process.env.WIKIDATA_TIMEOUT_MS ?? 20000) })
  const app = Fastify({ logger: opts.logger ?? false, requestIdHeader: 'x-request-id', genReqId: () => randomUUID(), ajv: { customOptions: { keywords: ['example'] } } })

  await app.register(swagger, {
    openapi: { info: { title: 'wikidata-adapter', version: '0.1.0', description: 'Adapter service of the Signals area: Wikidata -> normalised company/CEO JSON.' } },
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
    // 502 messages are ours ("wikidata timed out"), never a raw upstream body; other 5xx stay opaque
    return reply.status(status).send(envelope(req.id, code, status >= 500 && status !== 502 ? 'internal error' : err.message))
  })
  app.setNotFoundHandler((req, reply) => reply.status(404).send(envelope(req.id, 'not_found', 'route not found')))

  app.get('/health', { schema: { hide: true } }, async () => ({ status: 'ok' }))
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger())
  app.get<{ Querystring: { ids: string } }>('/companies', { schema: documented(listSchema, examples.list) }, async (req) => {
    const ids = [...new Set(req.query.ids.split(','))]
    return { items: toCompanies(await runQuery(buildQuery(ids)), ids) }
  })
  app.get<{ Querystring: { limit: number; max_age_days: number } }>('/companies/top', { schema: documented(topSchema, examples.top) }, async (req) => {
    const since = new Date(now().getTime() - req.query.max_age_days * 86_400_000)
    const caps = pickMarketCaps(await runQuery(buildTopQuery(since))).slice(0, req.query.limit)
    if (!caps.length) return { items: [] }
    const ids = caps.map((c) => c.id)
    const companies = toCompanies(await runQuery(buildQuery(ids)), ids) // 2nd call needs the ids of the 1st
    const items: TopCompany[] = companies.map((c) => {
      const { id, ...market_cap } = caps.find((m) => m.id === c.id)!
      return { ...c, market_cap }
    })
    return { items }
  })

  return app
}
