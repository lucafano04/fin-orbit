import type { UnavailableReason } from './types/unavailable-reason'

export const REASONS: Record<UnavailableReason, string> = {
  ceo_not_found: 'No CEO is listed on Wikidata.',
  birth_date_unknown: 'The CEO has no exact birth date on Wikidata, so there is no zodiac sign.',
  company_not_found: 'Not found on Wikidata as a business.',
  upstream_error: 'A data source did not answer. Try again later.',
}

// the server's 409 favourites_limit_reached, said to the user
export const LIMIT_REACHED = 'You can follow at most 50 companies.'
