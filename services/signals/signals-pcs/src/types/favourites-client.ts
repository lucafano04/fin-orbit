import type { Favourite } from './favourite.ts'

export interface FavouritesClient {
  list(userId: string, reqId: string): Promise<Favourite[]> // oldest first
  put(userId: string, companyId: string, companyName: string | null, reqId: string): Promise<Favourite>
  remove(userId: string, companyId: string, reqId: string): Promise<void> // idempotent
}
