import type { Favourite } from './favourite.ts'
import type { SignalResult } from './signal-result.ts'
import type { SkipReason } from './skip-reason.ts'

// A favourite with today's signal of its company (null + the reason when none can be built right now)
export type FavouriteView = Favourite & { signal: SignalResult | null; unavailable_reason: SkipReason | 'upstream_error' | null }
