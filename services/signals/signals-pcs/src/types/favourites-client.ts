import type { Favourite } from './favourite.ts'

// Port to the favourites of signals-data-service. Unlike the cache this is the user's own data:
// a failure is never ignored. `userId` is the uuid given by auth-service.
export interface FavouritesClient {
  list(userId: string, reqId: string): Promise<Favourite[]> // oldest first
  put(userId: string, companyId: string, companyName: string | null, reqId: string): Promise<Favourite>
  remove(userId: string, companyId: string, reqId: string): Promise<void> // idempotent
}
