import type { CompanyInfo } from './company-info.ts'
import type { TopCompanyInfo } from './top-company-info.ts'

// Port to wikidata-adapter
export interface WikidataClient {
  companies(ids: string[], reqId: string): Promise<CompanyInfo[]> // unknown ids are absent from the answer
  top(limit: number, reqId: string): Promise<TopCompanyInfo[]> // biggest market cap first
}
