import type { FavouriteView } from './favourite-view'

// GET /favourites
export interface FavouritesResponse {
  disclaimer: string
  items: FavouriteView[] // oldest first
}
