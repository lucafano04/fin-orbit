import type { Outcome } from './outcome.ts'

// result of one company of the list
export type BatchOutcome = Outcome | { ok: false; reason: 'upstream_error' }
