import type { Config } from '../config.ts'
import type { CompanyInfo } from '../types/company-info.ts'
import type { HttpCall } from '../types/http-call.ts'
import type { TopCompanyInfo } from '../types/top-company-info.ts'
import type { WikidataClient } from '../types/wikidata-client.ts'

export function wikidataClient(http: HttpCall, cfg: Config): WikidataClient {
  const service = 'wikidata-adapter'
  return {
    async companies(ids, reqId) {
      const body = await http<{ items: CompanyInfo[] }>(service, `${cfg.wikidataUrl}/companies?ids=${ids.join(',')}`, { reqId, timeoutMs: cfg.timeouts.wikidata })
      return body!.items
    },
    async top(limit, reqId) {
      const body = await http<{ items: TopCompanyInfo[] }>(service, `${cfg.wikidataUrl}/companies/top?limit=${limit}`, { reqId, timeoutMs: cfg.timeouts.wikidataTop })
      return body!.items
    },
  }
}
