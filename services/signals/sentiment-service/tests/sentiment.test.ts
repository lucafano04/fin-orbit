import { readFileSync } from 'node:fs'
import { beforeAll, describe, expect, it } from 'vitest'
import { buildApp } from '../src/app.ts'
import { analyze } from '../src/sentiment.ts'

describe('rules', () => {
  it.each([
    ['buy', 'Today brings wonderful opportunities and great happiness. Your hard work will be rewarded with success. Love and luck are on your side. Enjoy a fantastic evening with friends.'],
    ['sell', 'Terrible losses. Disaster ahead. Heartbreak and stress.'],
    // whole-text VADER compound would be 0.91 (buy): the per-sentence mean is what keeps it at hold
    ['hold', 'Great success and happiness await you. The meeting is at noon.'],
  ])('%s', (signal, text) => {
    expect(analyze(text).signal).toBe(signal)
  })

  it('handles text without sentence punctuation or letters', () => {
    for (const t of ['...', '!!!', 'x']) expect(Number.isFinite(analyze(t).score)).toBe(true)
  })

  it('is deterministic', () => {
    expect(analyze('Great success!')).toEqual(analyze('Great success!'))
  })
})

describe('api', () => {
  let app: Awaited<ReturnType<typeof buildApp>>
  beforeAll(async () => {
    app = await buildApp()
    await app.ready()
  })

  it('analyzes and echoes X-Request-Id', async () => {
    const r = await app.inject({ method: 'POST', url: '/analyze', headers: { 'x-request-id': 'abc' }, payload: { text: 'A wonderful day, great success!' } })
    expect(r.statusCode).toBe(200)
    expect(r.headers['x-request-id']).toBe('abc')
    expect(Object.keys(r.json()).sort()).toEqual(['score', 'signal'])
  })

  it.each([[{ text: '   ' }], [{}], [{ text: {} }], [{ text: 'x'.repeat(5001) }]])('422 validation_error for %j', async (payload) => {
    const r = await app.inject({ method: 'POST', url: '/analyze', payload })
    expect(r.statusCode).toBe(422)
    expect(r.json().error).toMatchObject({ code: 'validation_error' })
    expect(r.json().error.request_id).toBeTruthy()
  })

  it('400 on malformed JSON, 404 on unknown route', async () => {
    const bad = await app.inject({ method: 'POST', url: '/analyze', headers: { 'content-type': 'application/json' }, payload: '{nope' })
    expect([bad.statusCode, bad.json().error.code]).toEqual([400, 'bad_request'])
    const nf = await app.inject({ url: '/nope' })
    expect([nf.statusCode, nf.json().error.code]).toEqual([404, 'not_found'])
  })

  it('health', async () => {
    expect((await app.inject({ url: '/health' })).json()).toEqual({ status: 'ok' })
  })

  it('committed OpenAPI snapshot is current', () => {
    const file = new URL('../../../../docs/api/sentiment-service.openapi.json', import.meta.url)
    expect(JSON.parse(readFileSync(file, 'utf8')), 'run `npm run openapi` and commit').toEqual(JSON.parse(JSON.stringify(app.swagger())))
  })
})
