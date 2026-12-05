import type { CompanySignalResult } from './company-signal-result.ts'
import type { SkipReason } from './skip-reason.ts'

export type CompanyOutcome = { ok: true; result: CompanySignalResult } | { ok: false; reason: SkipReason }
