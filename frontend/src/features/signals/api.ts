// The calls of the Signals area. nginx serves signals-pcs under /api/signals/, hence the doubled "signals".
import { api } from '../../boot/api'
import type { CompanySignal } from './types/company-signal'
import type { Favourite } from './types/favourite'
import type { FavouritesResponse } from './types/favourites-response'
import type { TopResponse } from './types/top-response'

// a Wikidata item id: check a typed or linked id against it before calling the server
export const COMPANY_ID = /^Q[1-9][0-9]{0,9}$/

export function getTop(): Promise<TopResponse> {
  return api('/signals/signals/top?limit=10')
}

export function getCompany(id: string): Promise<CompanySignal> {
  return api(`/signals/signals/${id}`)
}

export function listFavourites(): Promise<FavouritesResponse> {
  return api('/signals/favourites')
}

export function putFavourite(id: string): Promise<Favourite> {
  return api(`/signals/favourites/${id}`, { method: 'PUT' })
}

export function deleteFavourite(id: string): Promise<void> {
  return api(`/signals/favourites/${id}`, { method: 'DELETE' })
}
