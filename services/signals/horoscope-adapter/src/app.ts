// horoscope-adapter, port 8202. Env: HOROSCOPE_BASE_URL, HOROSCOPE_USER_AGENT, HOROSCOPE_TIMEOUT_MS
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { dailyClient } from './horoscope.ts'
import { documented, examples } from './examples.ts'
import { SIGNS } from './signs.ts'
import type { FetchDaily } from './types/fetch-daily.ts'
import type { Sign } from './types/sign.ts'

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

const dailySchema = {
  summary: "Today's horoscope text (English) for a zodiac sign",
  description: 'The source serves only the current day and caches it; `date` is the day the source says the text is for.',
  querystring: {
    type: 'object',
    required: ['sign'],
    properties: { sign: { type: 'string', enum: [...SIGNS], description: 'Lowercase zodiac sign', examples: ['aries'] } },
  },
  response: {
    200: {
      type: 'object',
      required: ['sign', 'period', 'date', 'text'],
      properties: {
        sign: { type: 'string', enum: [...SIGNS] },
        period: { type: 'string', enum: ['daily'] },
        date: { type: 'string', examples: ['2026-11-27'] },
        text: { type: 'string' },
      },
    },
    422: errorSchema,
    502: errorSchema,
  },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large', 502: 'upstream_error' }

export async function buildApp(opts: { logger?: boolean; fetchDaily?: FetchDaily } = {}) {
  const fetchDaily =
    opts.fetchDaily ??
    dailyClient({
      baseUrl: process.env.HOROSCOPE_BASE_URL,
      userAgent: process.env.HOROSCOPE_USER_AGENT,
      timeoutMs: Number(process.env.HOROSCOPE_TIMEOUT_MS ?? 10000),
    })
  const app = Fastify({ logger: opts.logger ?? false, requestIdHeader: 'x-request-id', genReqId: () => randomUUID(), ajv: { customOptions: { keywords: ['example'] } } })

  await app.register(swagger, {
    openapi: { info: { title: 'horoscope-adapter', version: '0.1.0', description: 'Adapter service of the Signals area: horoscope source -> normalised daily horoscope JSON.' } },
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
    // 502 messages are written by us, the other 5xx stay generic
    return reply.status(status).send(envelope(req.id, code, status >= 500 && status !== 502 ? 'internal error' : err.message))
  })
  app.setNotFoundHandler((req, reply) => reply.status(404).send(envelope(req.id, 'not_found', 'route not found')))

  app.get('/health', { schema: { hide: true } }, async () => ({ status: 'ok' }))
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger())
  app.get<{ Querystring: { sign: Sign } }>('/horoscopes/daily', { schema: documented(dailySchema, examples.daily) }, async (req) => fetchDaily(req.query.sign))

  return app
}
