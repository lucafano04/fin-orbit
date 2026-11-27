// wikidata-adapter (Adapter layer, Signals area, port 8201).
//   npm run dev        -> http://localhost:8201 (Swagger UI at /docs, spec at /openapi.json)
//   npm test           -> unit + API tests (Wikidata is stubbed);  npm run typecheck
//   npm run openapi    -> regenerate docs/api/wikidata-adapter.openapi.json (commit it when the API changes)
//   curl 'localhost:8201/companies?ids=Q312,Q2283'      (Q312 = Apple, Q2283 = Microsoft; the query takes a few seconds)
// Env: WIKIDATA_USER_AGENT (Wikimedia asks for a descriptive UA, ideally with contact info), WIKIDATA_TIMEOUT_MS (default 20000).
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { sparqlClient, buildQuery, toCompanies, type RunQuery } from './wikidata.ts'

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
    200: {
      type: 'object',
      required: ['items'],
      properties: {
        items: {
          type: 'array',
          items: {
            type: 'object',
            required: ['id', 'name', 'ceo'],
            properties: { id: { type: 'string', examples: ['Q312'] }, name: { type: 'string', nullable: true, examples: ['Apple Inc.'] }, ceo: ceoSchema },
          },
        },
      },
    },
    422: errorSchema,
    502: errorSchema,
  },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large', 502: 'upstream_error' }

export async function buildApp(opts: { logger?: boolean; runQuery?: RunQuery } = {}) {
  const runQuery =
    opts.runQuery ?? sparqlClient({ userAgent: process.env.WIKIDATA_USER_AGENT, timeoutMs: Number(process.env.WIKIDATA_TIMEOUT_MS ?? 20000) })
  const app = Fastify({ logger: opts.logger ?? false, requestIdHeader: 'x-request-id', genReqId: () => randomUUID() })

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
  app.get<{ Querystring: { ids: string } }>('/companies', { schema: listSchema }, async (req) => {
    const ids = [...new Set(req.query.ids.split(','))]
    return { items: toCompanies(await runQuery(buildQuery(ids)), ids) }
  })

  return app
}
