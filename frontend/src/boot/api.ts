// The one way the app talks to the backend: fetch on /api (nginx routes it to the services), with the session token
// when there is one, and every failure as an ApiError whatever service answered.
// Not a Quasar boot file despite the folder (it is not listed in quasar.config): the pages and composables import it.

export class ApiError extends Error {
  status: number // 0 when there was no answer at all
  code: string
  requestId?: string

  constructor(status: number, code: string, message: string, requestId?: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    if (requestId !== undefined) this.requestId = requestId
  }
}

let hooks = { getToken: (): string | null => null, onUnauthorized: (_path: string): void => {} }

// set by the session: where the token comes from, and what to do when the server no longer accepts it
export function configureApi(next: { getToken: () => string | null; onUnauthorized: (path: string) => void }): void {
  hooks = next
}

// the two error shapes of this backend: {error:{code,message,request_id}} and FastAPI's {detail}
function toError(status: number, data: unknown): ApiError {
  const body = (data ?? {}) as { error?: { code?: string; message?: string; request_id?: string }; detail?: unknown }
  if (body.error) return new ApiError(status, body.error.code ?? 'http_error', body.error.message ?? `HTTP ${status}`, body.error.request_id)
  return new ApiError(status, 'http_error', typeof body.detail === 'string' ? body.detail : `HTTP ${status}`)
}

export async function api<T>(path: string, init: { method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'; body?: unknown } = {}): Promise<T> {
  const sent = hooks.getToken()
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (sent) headers.Authorization = `Bearer ${sent}`
  if (init.body !== undefined) headers['Content-Type'] = 'application/json'

  let response: Response
  let text: string
  try {
    response = await fetch(`/api${path}`, { method: init.method ?? 'GET', headers, body: init.body === undefined ? null : JSON.stringify(init.body) })
    text = await response.text()
  } catch {
    throw new ApiError(0, 'network', 'Cannot reach the server')
  }
  if (response.status === 204) return undefined as T

  let data: unknown
  let isJson = true
  try {
    data = JSON.parse(text)
  } catch {
    isJson = false // a proxy's HTML error page, or the app's index.html for a path nginx does not route
  }

  if (!response.ok) {
    // only the current session can expire: a late 401 for an old token changes nothing
    if (response.status === 401 && sent && hooks.getToken() === sent) hooks.onUnauthorized(path)
    throw toError(response.status, data)
  }
  if (!isJson) throw new ApiError(response.status, 'invalid_response', 'Unexpected answer from the server')
  return data as T
}
