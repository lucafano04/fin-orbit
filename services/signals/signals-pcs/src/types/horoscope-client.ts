import type { Horoscope } from './horoscope.ts'
import type { Sign } from './sign.ts'

export interface HoroscopeClient {
  daily(sign: Sign, reqId: string): Promise<Horoscope>
}
