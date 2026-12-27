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

const horoscope = { sign: 'aries', date: '2026-11-30', text: 'Things are likely to be pretty busy for Aries today.', fetched_at: '2026-11-30T13:22:30.000Z' }
const signalBody = { ceo_id: 'Q106028933', ceo_name: 'John Ternus', company_name: 'Apple Inc.', sign: 'taurus', horoscope_date: '2026-11-30', score: 0.183, signal: 'sell' }
const signal = { company_id: 'Q312', date: '2026-11-30', ...signalBody, computed_at: '2026-11-30T13:22:36.351Z' }
const topItems = [
  { id: 'Q312', name: 'Apple Inc.', ceo: { id: 'Q106028933', name: 'John Ternus', birth_date: '1975-05-19', birth_date_precision: 'day' }, market_cap: { amount: 5177000000000, currency: 'USD', as_of: '2026-11-14' } },
  { id: 'Q790060', name: 'Broadcom', ceo: { id: 'Q47672827', name: 'Tan Hock Eng', birth_date: null, birth_date_precision: 'year' }, market_cap: { amount: 1453000000000, currency: 'USD', as_of: '2026-11-21' } },
]
const top = { date: '2026-11-30', items: topItems, fetched_at: '2026-11-30T13:36:43.636Z' }
const favourite = { company_id: 'Q312', company_name: 'Apple Inc.', added_at: '2026-11-30T15:35:05.698Z' }
const invalid = err('validation_error', 'params/date must match format "date"')

export const examples = {
  getHoroscope: { response: { 200: horoscope, 404: err('not_found', 'horoscope not cached'), 422: invalid } },
  putHoroscope: { body: { text: horoscope.text }, response: { 200: horoscope, 422: err('validation_error', 'body/text must match pattern "\S"') } },
  getSignal: { response: { 200: signal, 404: err('not_found', 'signal not cached'), 422: invalid } },
  putSignal: { body: signalBody, response: { 200: signal, 422: err('validation_error', 'body/score must be <= 1') } },
  getTop: { response: { 200: top, 404: err('not_found', 'ranking not cached'), 422: invalid } },
  putTop: { body: { items: topItems }, response: { 200: top, 422: err('validation_error', 'body/items must NOT have fewer than 1 items') } },
  listFavourites: { response: { 200: { items: [favourite] }, 422: err('validation_error', 'params/user_id must match format "uuid"') } },
  putFavourite: { body: { company_name: 'Apple Inc.' }, response: { 200: favourite, 422: err('validation_error', 'params/company_id must match pattern "^Q[1-9][0-9]{0,9}$"') } },
  deleteFavourite: { response: { 422: err('validation_error', 'params/user_id must match format "uuid"') } },
}
