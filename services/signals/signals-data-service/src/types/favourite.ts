// A company a user keeps an eye on
export interface Favourite {
  company_id: string // Wikidata QID
  company_name: string | null // name at the time it was added (the PCS looked it up on Wikidata)
  added_at: string // ISO timestamp
}
