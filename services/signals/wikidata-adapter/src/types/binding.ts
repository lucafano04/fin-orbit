import type { Cell } from './cell.ts'

// One SPARQL result row: only the variables that the query selected, each optional
export type Binding = Partial<Record<'c' | 'cLabel' | 'ceo' | 'ceoLabel' | 'rank' | 'start' | 'dob' | 'prec' | 'amount' | 'when', Cell>>
