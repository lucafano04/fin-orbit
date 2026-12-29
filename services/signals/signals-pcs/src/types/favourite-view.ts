import type { Favourite } from './favourite.ts'
import type { SignalResult } from './signal-result.ts'
import type { SkipReason } from './skip-reason.ts'

// favourite with today's signal, or the reason why it is missing
export type FavouriteView = Favourite & { signal: SignalResult | null; unavailable_reason: SkipReason | 'upstream_error' | null }
