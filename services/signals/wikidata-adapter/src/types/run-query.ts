import type { Binding } from './binding.ts'

export type RunQuery = (sparql: string) => Promise<Binding[]>
