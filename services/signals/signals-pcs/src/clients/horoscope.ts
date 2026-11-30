import type { Config } from '../config.ts'
import type { Horoscope } from '../types/horoscope.ts'
import type { HoroscopeClient } from '../types/horoscope-client.ts'
import type { HttpCall } from '../types/http-call.ts'

export function horoscopeClient(http: HttpCall, cfg: Config): HoroscopeClient {
  return {
    async daily(sign, reqId) {
      return (await http<Horoscope>('horoscope-adapter', `${cfg.horoscopeUrl}/horoscopes/daily?sign=${sign}`, { reqId, timeoutMs: cfg.timeouts.horoscope }))!
    },
  }
}
