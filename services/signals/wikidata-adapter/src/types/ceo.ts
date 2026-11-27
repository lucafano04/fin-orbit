import type { DatePrecision } from './date-precision.ts'

export interface Ceo {
  id: string
  name: string | null
  birth_date: string | null // YYYY-MM-DD, only when Wikidata knows the exact day
  birth_date_precision: DatePrecision | null
}
