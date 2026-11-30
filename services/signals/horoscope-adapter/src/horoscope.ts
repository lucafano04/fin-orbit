// Horoscope adapter core: freehoroscopeapi.com client + normalisation into our own JSON.
// Stateless (no cache): caching per sign per day is the job of the area's data service (calling rule 6).
import { UpstreamError } from './upstream-error.ts'
import type { FetchDaily } from './types/fetch-daily.ts'
import type { Horoscope } from './types/horoscope.ts'
import type { Sign } from './types/sign.ts'

const DATE = /^\d{4}-\d{2}-\d{2}$/

// Source shape (checked 2026-11-27): {"data":{"date":"2026-11-27","period":"daily","sign":"Aries","horoscope":"..."}}.
// We validate it instead of trusting it: a wrong sign or an empty text would silently poison the sentiment step.
export function parseDaily(body: unknown, sign: Sign): Horoscope {
  const data = (body as { data?: Record<string, unknown> } | null)?.data
  const ok =
    data &&
    typeof data.horoscope === 'string' && data.horoscope.trim() !== '' &&
    typeof data.date === 'string' && DATE.test(data.date) &&
    data.period === 'daily' &&
    typeof data.sign === 'string' && data.sign.toLowerCase() === sign
  if (!ok) throw new UpstreamError('horoscope source returned an unexpected payload')
  return { sign, period: 'daily', date: data.date as string, text: (data.horoscope as string).trim() }
}

export function dailyClient(opts: { baseUrl?: string; userAgent?: string; timeoutMs?: number; fetchImpl?: typeof fetch } = {}): FetchDaily {
  const { baseUrl = 'https://freehoroscopeapi.com', userAgent = 'fin-orbit-horoscope-adapter/0.1 (university project)', timeoutMs = 10000, fetchImpl = fetch } = opts
  return async (sign) => {
    let res: Response
    try {
      res = await fetchImpl(`${baseUrl}/api/v1/get-horoscope/daily?sign=${sign}`, {
        headers: { accept: 'application/json', 'user-agent': userAgent },
        signal: AbortSignal.timeout(timeoutMs),
      })
    } catch (err) {
      throw new UpstreamError(err instanceof Error && err.name === 'TimeoutError' ? 'horoscope source timed out' : 'horoscope source unreachable')
    }
    if (!res.ok) throw new UpstreamError(`horoscope source responded ${res.status}`)
    let body: unknown
    try {
      body = await res.json()
    } catch {
      throw new UpstreamError('horoscope source returned an unreadable response')
    }
    return parseDaily(body, sign)
  }
}
