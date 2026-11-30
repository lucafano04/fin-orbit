import type { Favourite } from './favourite.ts'
import type { Sign } from './sign.ts'
import type { SignalInput } from './signal-input.ts'
import type { StoredHoroscope } from './stored-horoscope.ts'
import type { StoredSignal } from './stored-signal.ts'
import type { StoredTop } from './stored-top.ts'
import type { TopCompany } from './top-company.ts'

// Persistence port of the service. `put*` are idempotent upserts; `get*` return null on a cache miss.
export interface Store {
  ping(): Promise<void>
  getHoroscope(sign: Sign, date: string): Promise<StoredHoroscope | null>
  putHoroscope(sign: Sign, date: string, text: string): Promise<StoredHoroscope>
  getSignal(companyId: string, date: string): Promise<StoredSignal | null>
  putSignal(companyId: string, date: string, input: SignalInput): Promise<StoredSignal>
  getTop(date: string): Promise<StoredTop | null>
  putTop(date: string, items: TopCompany[]): Promise<StoredTop>
  // Favourites are not a cache: they are the user's own data. `userId` is the uuid given by auth-service.
  listFavourites(userId: string): Promise<Favourite[]> // oldest first
  putFavourite(userId: string, companyId: string, companyName: string | null): Promise<Favourite> // upsert, keeps added_at
  deleteFavourite(userId: string, companyId: string): Promise<void> // idempotent
}
