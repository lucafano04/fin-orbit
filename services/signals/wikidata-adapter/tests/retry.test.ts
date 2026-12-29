import { describe, expect, it } from 'vitest'
import { sparqlClient, UpstreamError } from '../src/wikidata.ts'

const ok = () => new Response(JSON.stringify({ results: { bindings: [{ c: { value: 'http://www.wikidata.org/entity/Q1' } }] } }), { status: 200 })
const status = (code: number, headers: Record<string, string> = {}) => new Response('x', { status: code, headers })

// A client whose fetch answers from a script, whose sleep only records the waits and whose clock only moves when told to.
function setup(script: (Response | Error)[], opts: { advance?: number; budgetMs?: number } = {}) {
  const waits: number[] = []
  let calls = 0
  let clock = 0
  const run = sparqlClient({
    maxRetries: 2,
    budgetMs: opts.budgetMs ?? 22000,
    now: () => clock,
    sleep: async (ms) => void (waits.push(ms), (clock += ms)),
    fetchImpl: async () => {
      calls++
      clock += opts.advance ?? 0 // time spent inside the attempt
      const next = script.shift()!
      if (next instanceof Error) throw next
      return next
    },
  })
  return { run, waits, calls: () => calls }
}

describe('sparqlClient retries', () => {
  it('429 with Retry-After: waits what Wikidata asks and then succeeds', async () => {
    const s = setup([status(429, { 'retry-after': '2' }), ok()])
    expect(await s.run('q')).toHaveLength(1)
    expect([s.waits, s.calls()]).toEqual([[2000], 2])
  })

  it.each([[502], [503], [504]])('%i is retried with our own back-off when there is no Retry-After', async (code) => {
    const s = setup([status(code), status(code), ok()])
    expect(await s.run('q')).toHaveLength(1)
    expect([s.waits, s.calls()]).toEqual([[1000, 2000], 3])
  })

  it('gives up after maxRetries and reports the last status', async () => {
    const s = setup([status(503), status(503), status(503), ok()])
    await expect(s.run('q')).rejects.toMatchObject({ message: 'wikidata responded 503', statusCode: 502 })
    expect(s.calls()).toBe(3) // 1 try + 2 retries, the 4th answer is never asked
  })

  it.each([[400], [403], [404], [500]])('%i is not retried', async (code) => {
    const s = setup([status(code), ok()])
    await expect(s.run('q')).rejects.toMatchObject({ message: `wikidata responded ${code}` })
    expect(s.calls()).toBe(1)
  })

  it('never waits more than 5 s, whatever Retry-After says', async () => {
    const s = setup([status(429, { 'retry-after': '120' }), ok()])
    await s.run('q')
    expect(s.waits).toEqual([5000])
  })

  it('a Retry-After that is not a number (an HTTP date) falls back to our back-off', async () => {
    const s = setup([status(429, { 'retry-after': 'Wed, 21 Oct 2026 07:28:00 GMT' }), ok()])
    await s.run('q')
    expect(s.waits).toEqual([1000])
  })

  it('does not start another attempt when the time budget is nearly gone (the caller is waiting)', async () => {
    const s = setup([status(502), ok()], { advance: 11000 }) // the 502 itself took 11 s, like the real one
    expect(await s.run('q')).toHaveLength(1) // 22 - 11 - 1 = 10 s left: retry allowed
    const t = setup([status(502), ok()], { advance: 20000 }) // 20 s spent: 2 s left
    await expect(t.run('q')).rejects.toMatchObject({ message: 'wikidata responded 502' })
    expect(t.calls()).toBe(1)
  })

  it('a timeout is not retried (it would only burn the budget); a network failure neither', async () => {
    const timeout = setup([Object.assign(new Error('t'), { name: 'TimeoutError' }), ok()])
    await expect(timeout.run('q')).rejects.toMatchObject({ message: 'wikidata timed out' })
    const down = setup([new TypeError('fetch failed'), ok()])
    await expect(down.run('q')).rejects.toBeInstanceOf(UpstreamError)
    expect([timeout.calls(), down.calls()]).toEqual([1, 1])
  })

  it('an unreadable 200 is an upstream error, not a retry', async () => {
    const s = setup([new Response('<html>', { status: 200 }), ok()])
    await expect(s.run('q')).rejects.toMatchObject({ message: 'wikidata returned an unreadable response' })
    expect(s.calls()).toBe(1)
  })
})
