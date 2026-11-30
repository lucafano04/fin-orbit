import type { CacheClient } from '../types/cache-client.ts'
import type { Config } from '../config.ts'
import type { HttpCall } from '../types/http-call.ts'
import type { StoredHoroscope } from '../types/stored-horoscope.ts'
import type { StoredSignal } from '../types/stored-signal.ts'
import type { StoredTop } from '../types/stored-top.ts'

export function cacheClient(http: HttpCall, cfg: Config): CacheClient {
  const service = 'signals-data-service'
  const t = cfg.timeouts.data
  return {
    getTop: (date, reqId) => http<StoredTop>(service, `${cfg.dataUrl}/top-companies/${date}`, { reqId, timeoutMs: t, notFoundIsNull: true }),
    async putTop(date, items, reqId) {
      return (await http<StoredTop>(service, `${cfg.dataUrl}/top-companies/${date}`, { method: 'PUT', body: { items }, reqId, timeoutMs: t }))!
    },
    getHoroscope: (sign, date, reqId) => http<StoredHoroscope>(service, `${cfg.dataUrl}/horoscopes/${sign}/${date}`, { reqId, timeoutMs: t, notFoundIsNull: true }),
    async putHoroscope(sign, date, text, reqId) {
      return (await http<StoredHoroscope>(service, `${cfg.dataUrl}/horoscopes/${sign}/${date}`, { method: 'PUT', body: { text }, reqId, timeoutMs: t }))!
    },
    getSignal: (companyId, date, reqId) => http<StoredSignal>(service, `${cfg.dataUrl}/signals/${companyId}/${date}`, { reqId, timeoutMs: t, notFoundIsNull: true }),
    async putSignal(companyId, date, input, reqId) {
      return (await http<StoredSignal>(service, `${cfg.dataUrl}/signals/${companyId}/${date}`, { method: 'PUT', body: input, reqId, timeoutMs: t }))!
    },
  }
}
