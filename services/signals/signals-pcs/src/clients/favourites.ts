import type { Config } from '../config.ts'
import type { Favourite } from '../types/favourite.ts'
import type { FavouritesClient } from '../types/favourites-client.ts'
import type { HttpCall } from '../types/http-call.ts'

export function favouritesClient(http: HttpCall, cfg: Config): FavouritesClient {
  const service = 'signals-data-service'
  const t = cfg.timeouts.data
  const base = (userId: string) => `${cfg.dataUrl}/users/${encodeURIComponent(userId)}/favourites`
  return {
    async list(userId, reqId) {
      return (await http<{ items: Favourite[] }>(service, base(userId), { reqId, timeoutMs: t }))!.items
    },
    async put(userId, companyId, companyName, reqId) {
      return (await http<Favourite>(service, `${base(userId)}/${companyId}`, { method: 'PUT', body: { company_name: companyName }, reqId, timeoutMs: t }))!
    },
    async remove(userId, companyId, reqId) {
      await http(service, `${base(userId)}/${companyId}`, { method: 'DELETE', reqId, timeoutMs: t })
    },
  }
}
