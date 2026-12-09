// What a favourite star can do right now, and the words that say it.
export function starState(star: { signedIn: boolean; loaded: boolean; loading: boolean; changing: boolean; starred: boolean }): {
  disabled: boolean
  label: string
} {
  // the list did not arrive and nothing is fetching it: pressing the star asks for it again
  if (star.signedIn && !star.loaded && !star.loading) return { disabled: false, label: 'Favourites not loaded, try again' }
  return {
    disabled: star.signedIn && (star.changing || !star.loaded),
    label: star.starred ? 'Remove from favourites' : 'Add to favourites',
  }
}
