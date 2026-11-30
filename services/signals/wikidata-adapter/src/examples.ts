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

const apple = { id: 'Q312', name: 'Apple Inc.', ceo: { id: 'Q106028933', name: 'John Ternus', birth_date: '1975-05-19', birth_date_precision: 'day' } }
const broadcom = { id: 'Q790060', name: 'Broadcom', ceo: { id: 'Q47672827', name: 'Tan Hock Eng', birth_date: null, birth_date_precision: 'year' } } // year only: no zodiac sign

export const examples = {
  list: {
    response: {
      200: { items: [apple, broadcom] },
      422: err('validation_error', 'querystring/ids must match pattern "^Q[1-9][0-9]{0,9}(,Q[1-9][0-9]{0,9}){0,24}$"'),
      502: err('upstream_error', 'wikidata responded 429'),
    },
  },
  top: {
    response: {
      200: {
        items: [
          { ...apple, market_cap: { amount: 5177000000000, currency: 'USD', as_of: '2026-11-14' } },
          { id: 'Q2283', name: 'Microsoft', ceo: { id: 'Q7426870', name: 'Satya Nadella', birth_date: '1967-08-19', birth_date_precision: 'day' }, market_cap: { amount: 3890000000000, currency: 'USD', as_of: '2026-11-14' } },
        ],
      },
      422: err('validation_error', 'querystring/limit must be <= 50'),
      502: err('upstream_error', 'wikidata timed out'),
    },
  },
}
