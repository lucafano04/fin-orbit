import type { Favourite } from './favourite'
import type { SignalResult } from './signal-result'
import type { UnavailableReason } from './unavailable-reason'

// a favourite with today's signal, or the reason there is none
export interface FavouriteView extends Favourite {
  signal: SignalResult | null
  unavailable_reason: UnavailableReason | null
}
