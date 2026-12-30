// JWT and user, saved in localStorage
import { computed, shallowRef } from 'vue'
import { api, ApiError, configureApi } from '../boot/api'
import type { AuthResponse } from '../types/auth-response'
import type { Session } from '../types/session'
import type { User } from '../types/user'

const KEY = 'fo.session'

// localStorage may be blocked (private mode)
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
    // stays in memory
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

// called after a 401, with the path of the request
export function onSessionExpired(handler: (path: string) => void): void {
  expired = handler
}

// at startup. If the server does not answer we stay logged in
export async function restoreSession(): Promise<void> {
  const token = session.value?.token
  if (!token) return
  try {
    const user = await api<User>('/auth/me')
    if (session.value?.token === token) save({ token, user })
  } catch (error) {
    // 401 already handled by onUnauthorized
    if (error instanceof ApiError && error.status === 404 && session.value?.token === token) save(null)
  }
}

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
