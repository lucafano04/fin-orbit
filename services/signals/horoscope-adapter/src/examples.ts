// OpenAPI examples (real values from live runs). tests/examples.test.ts checks them against the schemas.
const err = (code: string, message: string) => ({ error: { code, message, request_id: '7c1f0e52-2d0c-4a3e-9b66-0a3f4d6f9a10' } })

// Adds OpenAPI examples to a route schema without touching the schema itself: `body` for the request and one entry per
// response status. `example` is declared to Ajv in buildApp (ajv.customOptions.keywords); tests/examples.test.ts checks
// that every example is valid for its schema.
export function documented<S extends { body?: object; response?: Record<number, object> }>(schema: S, ex: { body?: unknown; response?: Record<number, unknown> }) {
  return {
    ...schema,
    ...(ex.body !== undefined && schema.body ? { body: { ...schema.body, example: ex.body } } : {}),
    response: Object.fromEntries(Object.entries(schema.response ?? {}).map(([code, s]) => [code, ex.response && code in ex.response ? { ...s, example: ex.response[Number(code)] } : s])),
  }
}

export const examples = {
  daily: {
    response: {
      200: {
        sign: 'aries',
        period: 'daily',
        date: '2026-11-30',
        text: "Things are likely to be pretty busy for Aries today, with a lot of different tasks and responsibilities competing for attention. It's a good idea to prioritize and focus on the most important things first, to avoid feeling overwhelmed.",
      },
      422: err('validation_error', 'querystring/sign must be equal to one of the allowed values'),
      502: err('upstream_error', 'horoscope source timed out'),
    },
  },
}
