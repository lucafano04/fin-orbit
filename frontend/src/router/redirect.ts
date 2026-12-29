// Where to go back to after signing in. Only a path of this app is accepted: one leading '/', no backslashes or control
// characters (browsers turn them into other addresses), and never the sign-in page itself.
export function safeRedirect(value: unknown): string {
  if (typeof value !== 'string' || !value.startsWith('/') || value.startsWith('//')) return '/'
  if (/[\\\x00-\x1f]/.test(value) || /^\/login(?:[/?#]|$)/.test(value)) return '/'
  return value
}

export function loginLocation(from: string): { path: '/login'; query: { redirect: string } } {
  return { path: '/login', query: { redirect: from } }
}
