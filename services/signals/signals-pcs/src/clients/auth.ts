import type { AuthClient } from '../types/auth-client.ts'
import type { Config } from '../config.ts'
import type { HttpCall } from '../types/http-call.ts'
import { UpstreamError } from '../upstream-error.ts'

// auth-service (Dev A): GET /me with `Authorization: Bearer <jwt>` -> {id (uuid), display_name, username, avatar_url, created_at}.
// 401/403 = missing or invalid token, 404 = the user of a valid token no longer exists: all mean "not logged in".
export function authClient(http: HttpCall, cfg: Config): AuthClient {
  return {
    async identify(authorization, reqId) {
      if (!authorization) return null // nothing to check: do not bother auth-service
      const me = await http<{ id?: unknown; display_name?: unknown }>('auth-service', `${cfg.authUrl}/me`, {
        headers: { authorization },
        reqId,
        timeoutMs: cfg.timeouts.auth,
        nullOn: [401, 403, 404],
      })
      if (!me) return null
      if (typeof me.id !== 'string' || !me.id) throw new UpstreamError('auth-service returned an unexpected payload')
      return { id: me.id, display_name: typeof me.display_name === 'string' ? me.display_name : '' }
    },
  }
}
