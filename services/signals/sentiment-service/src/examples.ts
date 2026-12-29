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
  analyze: {
    body: { text: 'Today brings wonderful opportunities and great happiness. Your hard work will be rewarded with success. Love and luck are on your side. Enjoy a fantastic evening with friends.' },
    response: { 200: { score: 0.8411, signal: 'buy' }, 422: err('validation_error', 'body/text must match pattern "\S"') },
  },
}
