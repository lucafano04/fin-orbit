import type { Outcome } from './outcome.ts'

// Outcome of one company inside a batch: a lower-layer failure only affects that company, not the whole answer
export type BatchOutcome = Outcome | { ok: false; reason: 'upstream_error' }
