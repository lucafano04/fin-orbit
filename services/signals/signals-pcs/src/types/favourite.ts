// A company a user follows, as stored by signals-data-service
export interface Favourite {
  company_id: string // Wikidata QID
  company_name: string | null
  added_at: string // ISO timestamp
}
