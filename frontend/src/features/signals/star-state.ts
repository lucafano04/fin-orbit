export function starState(star: { signedIn: boolean; loaded: boolean; loading: boolean; changing: boolean; starred: boolean }): {
  disabled: boolean
  label: string
} {
  // loading failed: clicking the star tries again
  if (star.signedIn && !star.loaded && !star.loading) return { disabled: false, label: 'Favourites not loaded, try again' }
  return {
    disabled: star.signedIn && (star.changing || !star.loaded),
    label: star.starred ? 'Remove from favourites' : 'Add to favourites',
  }
}
