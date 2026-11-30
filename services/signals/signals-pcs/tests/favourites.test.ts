import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { MAX_FAVOURITES } from '../src/flow.ts'
import { ALICE, asAlice, asBob, BOB, company, fakes, NOW, TODAY } from './fakes.ts'

const apple = company('Q312', 'Apple Inc.', '1975-05-19', 'John Ternus') // taurus
const msft = company('Q2283', 'Microsoft', '1967-08-19', 'Satya Nadella') // leo
const noBirth = company('Q790060', 'Broadcom', null, 'Hock Tan')
const noCeo: ReturnType<typeof company> = { id: 'Q99', name: 'Ghost Corp', ceo: null }

async function setup(companies = [apple, msft, noBirth, noCeo]) {
  const f = fakes({ companies })
  const app = await buildApp({ clients: f.clients, now: () => NOW })
  await app.ready()
  const add = (id: string, headers: Record<string, string> = asAlice) => app.inject({ method: 'PUT', url: `/favourites/${id}`, headers })
  return { ...f, app, add }
}

describe('authentication (every /favourites route)', () => {
  it.each([
    ['GET', '/favourites'],
    ['PUT', '/favourites/Q312'],
    ['DELETE', '/favourites/Q312'],
  ] as const)('%s %s without a login is a 401 and nothing else is touched', async (method, url) => {
    const { app, calls } = await setup()
    const r = await app.inject({ method, url })
    expect([r.statusCode, r.json().error.code]).toEqual([401, 'unauthorized'])
    expect(r.headers['www-authenticate']).toBe('Bearer')
    expect(calls).toEqual(['auth.identify:no-header'])
  })

  it('a token that auth-service rejects is a 401', async () => {
    const { app, calls } = await setup()
    const r = await app.inject({ url: '/favourites', headers: { authorization: 'Bearer forged' } })
    expect(r.statusCode).toBe(401)
    expect(calls).toEqual(['auth.identify:with-header'])
  })

  it('authentication comes before validation: a bad token with a bad id is 401, not 422', async () => {
    const { app } = await setup()
    expect((await app.inject({ method: 'PUT', url: '/favourites/not-a-qid', headers: { authorization: 'Bearer forged' } })).statusCode).toBe(401)
    expect((await app.inject({ method: 'PUT', url: '/favourites/not-a-qid', headers: asAlice })).statusCode).toBe(422)
  })

  it('the user is the uuid that auth-service answers, and the request id travels to every downstream call', async () => {
    const { app, calls, reqIds } = await setup()
    await app.inject({ method: 'PUT', url: '/favourites/Q312', headers: { ...asAlice, 'x-request-id': 'trace-fav' } })
    expect(calls).toEqual(['auth.identify:with-header', `favourites.list:${ALICE}`, 'wikidata.companies:Q312', `favourites.put:${ALICE}/Q312`])
    expect([...reqIds]).toEqual(['trace-fav'])
  })

  it('identity comes ONLY from auth-service: a user id sent by the client (header or query) is ignored', async () => {
    const { app, favs } = await setup()
    const spoof = { ...asAlice, 'x-user-id': BOB, 'x-forwarded-user': BOB }
    expect((await app.inject({ method: 'PUT', url: `/favourites/Q312?user_id=${BOB}&userId=${BOB}`, headers: spoof })).statusCode).toBe(200)
    expect([...favs.keys()]).toEqual([ALICE]) // stored for Alice, whatever the request claimed
    await app.inject({ method: 'PUT', url: '/favourites/Q2283', headers: asBob })
    const list = await app.inject({ url: `/favourites?user_id=${BOB}`, headers: spoof })
    expect(list.json().items.map((i: { company_id: string }) => i.company_id)).toEqual(['Q312']) // Alice's list, not Bob's
    await app.inject({ method: 'DELETE', url: `/favourites/Q2283?user_id=${BOB}`, headers: spoof })
    expect([...favs.get(BOB)!.keys()]).toEqual(['Q2283']) // Bob's favourite survived Alice's delete
  })

  it('auth-service down is a 502 naming it (not a 401: the user may well be logged in)', async () => {
    const { app, state } = await setup()
    state.authDown = true
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    expect([r.statusCode, r.json().error.code, r.json().error.message]).toEqual([502, 'upstream_error', 'auth-service unreachable'])
  })

  it('the public routes need no login and never call auth-service', async () => {
    const { app, calls } = await setup()
    await app.inject({ url: '/signals/Q312' })
    expect(calls.some((c) => c.startsWith('auth.'))).toBe(false)
  })
})

describe('PUT /favourites/:company_id', () => {
  it('adds a company after checking it on Wikidata, and stores its name', async () => {
    const { app, add, favs } = await setup()
    const r = await add('Q312')
    expect(r.statusCode).toBe(200)
    expect(r.json()).toEqual({ company_id: 'Q312', company_name: 'Apple Inc.', added_at: NOW.toISOString() })
    expect([...favs.get(ALICE)!.keys()]).toEqual(['Q312'])
  })

  it('adding a company that is already there is free: no Wikidata call, nothing duplicated', async () => {
    const { app, add, calls, favs } = await setup()
    await add('Q312')
    calls.length = 0
    expect((await add('Q312')).statusCode).toBe(200)
    expect(calls.filter((c) => c.startsWith('wikidata.') || c.startsWith('favourites.put'))).toEqual([])
    expect(favs.get(ALICE)!.size).toBe(1)
  })

  it('404 not_found when Wikidata has no such business, and nothing is stored', async () => {
    const { add, favs } = await setup()
    const r = await add('Q5')
    expect([r.statusCode, r.json().error.code]).toEqual([404, 'not_found'])
    expect(favs.size).toBe(0)
  })

  it(`409 favourites_limit_reached at ${MAX_FAVOURITES} favourites, without asking Wikidata`, async () => {
    const { add, favs, calls } = await setup()
    favs.set(ALICE, new Map(Array.from({ length: MAX_FAVOURITES }, (_, i) => [`Q${1000 + i}`, { company_id: `Q${1000 + i}`, company_name: null, added_at: NOW.toISOString() }])))
    const r = await add('Q312')
    expect([r.statusCode, r.json().error.code]).toEqual([409, 'favourites_limit_reached'])
    expect(calls.some((c) => c.startsWith('wikidata.'))).toBe(false)
    expect((await add('Q1000')).statusCode).toBe(200) // one that is already there still answers
  })

  it.each([['312'], ['q312'], ['Q0'], ['Q312;DROP']])('422 for the id %s', async (id) => {
    const { add } = await setup()
    expect((await add(id)).statusCode).toBe(422)
  })

  it('a failing data service is a 502, never silently ignored', async () => {
    const { add, state } = await setup()
    state.favouritesDown = true
    const r = await add('Q312')
    expect([r.statusCode, r.json().error.message]).toEqual([502, 'signals-data-service unreachable'])
  })
})

describe('GET /favourites', () => {
  it('an empty list asks nothing else', async () => {
    const { app, calls } = await setup()
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    expect(r.json()).toMatchObject({ items: [] })
    expect(r.json().disclaimer).toMatch(/not financial advice/)
    expect(calls).toEqual(['auth.identify:with-header', `favourites.list:${ALICE}`])
  })

  it("lists the user's favourites oldest first, each with today's signal; all cold companies share ONE Wikidata call", async () => {
    const { app, add, calls } = await setup()
    await add('Q312')
    await add('Q2283')
    calls.length = 0
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    const items = r.json().items
    expect(items.map((i: { company_id: string }) => i.company_id)).toEqual(['Q312', 'Q2283'])
    expect(items[0]).toMatchObject({ company_name: 'Apple Inc.', unavailable_reason: null, signal: { company_id: 'Q312', date: TODAY, sign: 'taurus', signal: 'buy', cached: false } })
    expect(items[1].signal).toMatchObject({ sign: 'leo', cached: false })
    expect(calls.filter((c) => c.startsWith('wikidata.'))).toEqual(['wikidata.companies:Q312,Q2283']) // one batch, not one call each

    calls.length = 0
    const again = await app.inject({ url: '/favourites', headers: asAlice })
    expect(again.json().items.map((i: { signal: { cached: boolean } }) => i.signal.cached)).toEqual([true, true])
    expect(calls.some((c) => c.startsWith('wikidata.') || c.startsWith('sentiment') || c.startsWith('horoscopes.'))).toBe(false) // all from the cache
  })

  it('a favourite without a signal keeps its place, with null and the reason; the others are not affected', async () => {
    const { app, add } = await setup()
    for (const id of ['Q312', 'Q790060', 'Q99']) await add(id)
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    expect(r.statusCode).toBe(200)
    expect(r.json().items.map((i: { company_id: string; signal: unknown; unavailable_reason: string | null }) => [i.company_id, i.signal === null, i.unavailable_reason])).toEqual([
      ['Q312', false, null], ['Q790060', true, 'birth_date_unknown'], ['Q99', true, 'ceo_not_found'],
    ])
  })

  it('a company that vanished from Wikidata is reported, not fatal', async () => {
    const { app, favs } = await setup()
    favs.set(ALICE, new Map([['Q404', { company_id: 'Q404', company_name: 'Gone Inc.', added_at: NOW.toISOString() }]]))
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    expect(r.json().items[0]).toMatchObject({ company_id: 'Q404', signal: null, unavailable_reason: 'company_not_found' })
  })

  it('Wikidata or the sentiment service failing only marks the favourites that needed them (upstream_error)', async () => {
    const wd = await setup()
    await wd.add('Q312')
    wd.state.wikidataDown = true
    const r1 = await wd.app.inject({ url: '/favourites', headers: asAlice })
    expect([r1.statusCode, r1.json().items[0].unavailable_reason, r1.json().items[0].company_name]).toEqual([200, 'upstream_error', 'Apple Inc.'])

    const se = await setup()
    await se.add('Q312')
    se.state.sentimentDown = true
    const r2 = await se.app.inject({ url: '/favourites', headers: asAlice })
    expect([r2.statusCode, r2.json().items[0].unavailable_reason]).toEqual([200, 'upstream_error'])
  })

  it('a favourite whose signal is already cached is still served when Wikidata is down', async () => {
    const { app, add, state } = await setup()
    await add('Q312')
    await app.inject({ url: '/favourites', headers: asAlice }) // computes and caches
    state.wikidataDown = true
    const r = await app.inject({ url: '/favourites', headers: asAlice })
    expect(r.json().items[0]).toMatchObject({ unavailable_reason: null, signal: { cached: true } })
  })

  it('every user only sees their own list', async () => {
    const { app, add } = await setup()
    await add('Q312', asAlice)
    await add('Q2283', asBob)
    const a = await app.inject({ url: '/favourites', headers: asAlice })
    const b = await app.inject({ url: '/favourites', headers: asBob })
    expect(a.json().items.map((i: { company_id: string }) => i.company_id)).toEqual(['Q312'])
    expect(b.json().items.map((i: { company_id: string }) => i.company_id)).toEqual(['Q2283'])
  })

  it('a failing data service is a 502', async () => {
    const { app, state } = await setup()
    state.favouritesDown = true
    expect((await app.inject({ url: '/favourites', headers: asAlice })).statusCode).toBe(502)
  })

  it('more than 25 cold favourites are looked up in batches of 25', async () => {
    const many = Array.from({ length: 30 }, (_, i) => company(`Q${2000 + i}`, `Co ${i}`))
    const { app, favs, calls } = await setup(many)
    favs.set(BOB, new Map(many.map((c) => [c.id, { company_id: c.id, company_name: c.name, added_at: NOW.toISOString() }])))
    const r = await app.inject({ url: '/favourites', headers: asBob })
    expect(r.json().items).toHaveLength(30)
    expect(calls.filter((c) => c.startsWith('wikidata.companies:')).map((c) => c.split(':')[1].split(',').length).sort((a, b) => a - b)).toEqual([5, 25])
    expect(calls.filter((c) => c === 'horoscopes.daily:taurus')).toHaveLength(1) // 30 CEOs, one sign, one call
  })
})

describe('DELETE /favourites/:company_id', () => {
  it('removes only the favourite of the caller and is idempotent', async () => {
    const { app, add, favs } = await setup()
    await add('Q312', asAlice)
    await add('Q312', asBob)
    for (let i = 0; i < 2; i++) {
      const r = await app.inject({ method: 'DELETE', url: '/favourites/Q312', headers: asAlice })
      expect([r.statusCode, r.body]).toEqual([204, ''])
    }
    expect(favs.get(ALICE)!.size).toBe(0)
    expect(favs.get(BOB)!.size).toBe(1) // Bob's untouched
  })

  it('422 for a bad id', async () => {
    const { app } = await setup()
    expect((await app.inject({ method: 'DELETE', url: '/favourites/312', headers: asAlice })).statusCode).toBe(422)
  })
})

describe('OpenAPI', () => {
  it('the snapshot is current and the private routes declare the bearer scheme', async () => {
    const { app } = await setup()
    const spec = JSON.parse(JSON.stringify(app.swagger()))
    expect(spec.components.securitySchemes.bearerAuth).toMatchObject({ type: 'http', scheme: 'bearer' })
    for (const [path, method] of [['/favourites', 'get'], ['/favourites/{company_id}', 'put'], ['/favourites/{company_id}', 'delete']]) expect(spec.paths[path][method].security).toEqual([{ bearerAuth: [] }])
    expect(spec.paths['/signals/{company_id}'].get.security).toBeUndefined() // public
    const file = new URL('../../../../docs/api/signals-pcs.openapi.json', import.meta.url)
    expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(spec)
  })
})
