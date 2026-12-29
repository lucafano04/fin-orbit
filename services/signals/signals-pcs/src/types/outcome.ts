import type { SignalResult } from './signal-result.ts'
import type { SkipReason } from './skip-reason.ts'

export type Outcome = { ok: true; result: SignalResult } | { ok: false; reason: SkipReason }
