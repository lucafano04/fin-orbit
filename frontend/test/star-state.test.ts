import { expect, it } from 'vitest'
import { starState } from '../src/features/signals/star-state'

const base = { signedIn: true, loaded: true, loading: false, changing: false, starred: false }

it('says what pressing it does', () => {
  expect(starState(base)).toEqual({ disabled: false, label: 'Add to favourites' })
  expect(starState({ ...base, starred: true })).toEqual({ disabled: false, label: 'Remove from favourites' })
  expect(starState({ ...base, signedIn: false, loaded: false }).disabled).toBe(false) // it invites to sign in
})

it('waits while the list is on its way or this company is being saved', () => {
  expect(starState({ ...base, loaded: false, loading: true }).disabled).toBe(true)
  expect(starState({ ...base, changing: true }).disabled).toBe(true)
})

it('after the list failed to load it can be pressed to try again, and says so', () => {
  expect(starState({ ...base, loaded: false, loading: false })).toEqual({ disabled: false, label: 'Favourites not loaded, try again' })
})
