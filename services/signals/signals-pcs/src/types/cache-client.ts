import type { Sign } from './sign.ts'
import type { SignalInput } from './signal-input.ts'
import type { StoredHoroscope } from './stored-horoscope.ts'
import type { StoredSignal } from './stored-signal.ts'

// Port to signals-data-service (PostgreSQL cache). get* return null on a miss.
export interface CacheClient {
  getHoroscope(sign: Sign, date: string, reqId: string): Promise<StoredHoroscope | null>
  putHoroscope(sign: Sign, date: string, text: string, reqId: string): Promise<StoredHoroscope>
  getSignal(companyId: string, date: string, reqId: string): Promise<StoredSignal | null>
  putSignal(companyId: string, date: string, input: SignalInput, reqId: string): Promise<StoredSignal>
}
