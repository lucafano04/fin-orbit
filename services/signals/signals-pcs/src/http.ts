import { UpstreamError } from './upstream-error.ts'
import type { HttpCall } from './types/http-call.ts'

// JSON call to another service, forwards X-Request-Id
export function createHttp(fetchImpl: typeof fetch = fetch): HttpCall {
  return async <T>(
    service: string,
    url: string,
    opts: { method?: string; body?: unknown; headers?: Record<string, string>; reqId: string; timeoutMs: number; nullOn?: number[] },
  ) => {
    const hasBody = opts.body !== undefined
    let res: Response
    try {
      res = await fetchImpl(url, {
        method: opts.method ?? 'GET',
        headers: { accept: 'application/json', ...opts.headers, 'x-request-id': opts.reqId, ...(hasBody ? { 'content-type': 'application/json' } : {}) },
        body: hasBody ? JSON.stringify(opts.body) : undefined,
        signal: AbortSignal.timeout(opts.timeoutMs),
      })
    } catch (err) {
      throw new UpstreamError(`${service} ${err instanceof Error && err.name === 'TimeoutError' ? 'timed out' : 'unreachable'}`)
    }
    if (opts.nullOn?.includes(res.status)) return null
    if (!res.ok) throw new UpstreamError(`${service} responded ${res.status}`)
    if (res.status === 204) return null
    try {
      return (await res.json()) as T
    } catch {
      throw new UpstreamError(`${service} returned an unreadable response`)
    }
  }
}
