// sentiment-service (Business Logic layer, Signals area, port 8204).
//   npm run dev        -> http://localhost:8204 (Swagger UI at /docs, spec at /openapi.json)
//   npm test           -> unit + API tests;  npm run typecheck
//   npm run openapi    -> regenerate docs/api/sentiment-service.openapi.json (commit it when the API changes)
//   curl -X POST localhost:8204/analyze -H 'Content-Type: application/json' -d '{"text":"A great day for new beginnings."}'
import { randomUUID } from 'node:crypto'
import Fastify from 'fastify'
import swagger from '@fastify/swagger'
import swaggerUi from '@fastify/swagger-ui'
import { analyze } from './sentiment.ts'
import { documented, examples } from './examples.ts'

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

const analyzeSchema = {
  summary: 'Sentiment of an English text and the resulting fictional signal (not financial advice)',
  body: {
    type: 'object',
    required: ['text'],
    properties: {
      // pattern: at least one non-whitespace character
      text: { type: 'string', minLength: 1, maxLength: 5000, pattern: '\\S', examples: ['A great day for new beginnings.'] },
    },
  },
  response: {
    200: {
      type: 'object',
      required: ['score', 'signal'],
      properties: {
        score: { type: 'number', description: 'Mean VADER compound score per sentence, -1 (very negative) to 1 (very positive)' },
        signal: { type: 'string', enum: ['buy', 'hold', 'sell'] },
      },
    },
    422: errorSchema,
  },
} as const

const HTTP_CODES: Record<number, string> = { 400: 'bad_request', 404: 'not_found', 405: 'method_not_allowed', 413: 'payload_too_large' }

export async function buildApp(logger = false) {
  const app = Fastify({ logger, requestIdHeader: 'x-request-id', genReqId: () => randomUUID(), ajv: { customOptions: { keywords: ['example'] } } })

  await app.register(swagger, {
    openapi: { info: { title: 'sentiment-service', version: '0.1.0', description: 'Business Logic service of the Signals area. Fictional, not financial advice.' } },
  })
  await app.register(swaggerUi, { routePrefix: '/docs' })

  app.addHook('onSend', async (req, reply) => {
    reply.header('X-Request-Id', req.id)
  })

  const fail = (reqId: string, status: number, code: string, message: string) => ({ status, body: { error: { code, message, request_id: reqId } } })

  app.setErrorHandler((err: Error & { validation?: unknown; statusCode?: number }, req, reply) => {
    const status = err.validation ? 422 : (err.statusCode ?? 500)
    const code = err.validation ? 'validation_error' : status >= 500 ? 'internal_error' : (HTTP_CODES[status] ?? 'http_error')
    if (status >= 500) req.log.error(err)
    const { body } = fail(req.id, status, code, status >= 500 ? 'internal error' : err.message)
    return reply.status(status).send(body)
  })
  app.setNotFoundHandler((req, reply) => reply.status(404).send(fail(req.id, 404, 'not_found', 'route not found').body))

  app.get('/health', { schema: { hide: true } }, async () => ({ status: 'ok' }))
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger())
  app.post<{ Body: { text: string } }>('/analyze', { schema: documented(analyzeSchema, examples.analyze) }, async (req) => analyze(req.body.text))

  return app
}
