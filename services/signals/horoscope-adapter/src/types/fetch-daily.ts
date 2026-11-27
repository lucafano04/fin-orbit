import type { Horoscope } from './horoscope.ts'
import type { Sign } from './sign.ts'

export type FetchDaily = (sign: Sign) => Promise<Horoscope>
