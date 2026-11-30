import type { User } from './user.ts'

// Port to auth-service. The PCS does not verify tokens itself: it asks auth-service who the caller is.
export interface AuthClient {
  // `authorization` is the caller's `Authorization: Bearer ...` header as received. null = not logged in
  // (no header, or auth-service rejected the token). Throws UpstreamError when auth-service itself fails.
  identify(authorization: string | undefined, reqId: string): Promise<User | null>
}
