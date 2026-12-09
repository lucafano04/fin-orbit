// The session, shared by the whole app: the JWT of auth-service and the user, kept in localStorage so that a reload stays
// signed in. Importing this module wires it to the HTTP client (token on every call, session dropped on a 401).
import { computed, shallowRef } from 'vue'
import { api, ApiError, configureApi } from '../boot/api'
import type { AuthResponse } from '../types/auth-response'
import type { Session } from '../types/session'
import type { User } from '../types/user'

const KEY = 'fo.session'

// storage can be missing or refuse to work (private mode, quota, blocked): then the session lives in memory only
function read(): Session | null {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Partial<Session> | null
    const ok = typeof value?.token === 'string' && typeof value.user?.id === 'string' && typeof value.user.display_name === 'string'
    return ok ? (value as Session) : null
  } catch {
    return null
  }
}

const session = shallowRef<Session | null>(read())

function save(next: Session | null): void {
  session.value = next
  try {
    if (next) localStorage.setItem(KEY, JSON.stringify(next))
    else localStorage.removeItem(KEY)
  } catch {
    // kept in memory only
  }
}

let expired = (_path: string): void => {}

configureApi({
  getToken: () => session.value?.token ?? null,
  onUnauthorized: (path) => {
    save(null)
    expired(path)
  },
})

// told after a 401 has dropped the session, with the API path that was refused
export function onSessionExpired(handler: (path: string) => void): void {
  expired = handler
}

// at start: is the stored token still good? Only a clear "no" signs the user out, never a failure of the server
export async function restoreSession(): Promise<void> {
  const token = session.value?.token
  if (!token) return
  try {
    const user = await api<User>('/auth/me')
    if (session.value?.token === token) save({ token, user })
  } catch (error) {
    // a 401 has already been handled by onUnauthorized
    if (error instanceof ApiError && error.status === 404 && session.value?.token === token) save(null)
  }
}

// can a sign-in work right now? Only the auth service itself saying so counts, not an error page of nginx
export async function authAvailable(): Promise<boolean> {
  try {
    await api('/auth/health')
    return true
  } catch {
    return false
  }
}

const user = computed(() => session.value?.user ?? null)
const isLoggedIn = computed(() => session.value !== null)

async function loginWithTelegram(idToken: string): Promise<void> {
  const answer = await api<AuthResponse>('/auth/telegram', { method: 'POST', body: { id_token: idToken } })
  save({ token: answer.access_token, user: answer.user })
}

export function useSession() {
  return { user, isLoggedIn, loginWithTelegram, logout: () => save(null) }
}
