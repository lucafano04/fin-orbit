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

const disclaimer = 'Entertainment only: fictional signals derived from horoscopes, not financial advice.'
const apple = { company_id: 'Q312', date: '2026-11-30', ceo: { id: 'Q106028933', name: 'John Ternus' }, sign: 'taurus', horoscope_date: '2026-11-30', score: 0.183, signal: 'sell', computed_at: '2026-11-30T13:22:36.351Z', cached: false }
const microsoft = { company_id: 'Q2283', date: '2026-11-30', ceo: { id: 'Q7426870', name: 'Satya Nadella' }, sign: 'leo', horoscope_date: '2026-11-30', score: 0.6554, signal: 'buy', computed_at: '2026-11-30T13:22:38.120Z', cached: true }
const favourite = { company_id: 'Q312', company_name: 'Apple Inc.', added_at: '2026-11-30T15:35:05.698Z' }
const unauthorized = err('unauthorized', 'missing or invalid session')
const badId = err('validation_error', 'params/company_id must match pattern "^Q[1-9][0-9]{0,9}$"')

export const examples = {
  company: {
    response: {
      200: { disclaimer, ...apple, company_name: 'Apple Inc.', horoscope_text: 'A steady day: patience will serve you better than haste.' },
      404: err('not_found', 'company not found on Wikidata (or not a business)'),
      422: err('birth_date_unknown', 'the CEO has no exact birth date on Wikidata, so there is no zodiac sign'),
      502: err('upstream_error', 'wikidata-adapter timed out'),
    },
  },
  top: {
    response: {
      200: {
        disclaimer,
        date: '2026-11-30',
        ranking_cached: true,
        items: [
          { ...apple, cached: true, company_name: 'Apple Inc.', market_cap: { amount: 5177000000000, currency: 'USD', as_of: '2026-11-14' } },
          { ...microsoft, company_name: 'Microsoft', market_cap: { amount: 3890000000000, currency: 'USD', as_of: '2026-11-14' } },
        ],
        skipped: [{ company_id: 'Q790060', company_name: 'Broadcom', reason: 'birth_date_unknown' }],
      },
      422: err('validation_error', 'querystring/limit must be <= 15'),
      502: err('upstream_error', 'wikidata-adapter responded 502'),
    },
  },
  listFavourites: {
    response: {
      200: {
        disclaimer,
        items: [
          { ...favourite, signal: { ...apple, cached: true }, unavailable_reason: null },
          { company_id: 'Q790060', company_name: 'Broadcom', added_at: '2026-11-30T15:36:12.100Z', signal: null, unavailable_reason: 'birth_date_unknown' },
        ],
      },
      401: unauthorized,
      502: err('upstream_error', 'auth-service unreachable'),
    },
  },
  addFavourite: {
    response: {
      200: favourite,
      401: unauthorized,
      404: err('not_found', 'company not found on Wikidata (or not a business)'),
      409: err('favourites_limit_reached', 'at most 50 favourites per user'),
      422: badId,
      502: err('upstream_error', 'wikidata-adapter timed out'),
    },
  },
  removeFavourite: { response: { 401: unauthorized, 422: badId, 502: err('upstream_error', 'signals-data-service unreachable') } },
}
