// CEO as returned by wikidata-adapter
export interface CeoInfo {
  id: string
  name: string | null
  birth_date: string | null // YYYY-MM-DD, only when the exact day is known
  birth_date_precision: 'day' | 'month' | 'year' | null
}
