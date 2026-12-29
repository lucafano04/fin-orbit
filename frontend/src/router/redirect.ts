// page to open after the login, only paths of this site
export function safeRedirect(value: unknown): string {
  if (typeof value !== 'string' || !value.startsWith('/') || value.startsWith('//')) return '/'
  if (/[\\\x00-\x1f]/.test(value) || /^\/login(?:[/?#]|$)/.test(value)) return '/'
  return value
}

export function loginLocation(from: string): { path: '/login'; query: { redirect: string } } {
  return { path: '/login', query: { redirect: from } }
}
