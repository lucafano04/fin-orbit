import type { Ceo } from './ceo.ts'

export interface Company {
  id: string
  name: string | null
  ceo: Ceo | null
}
