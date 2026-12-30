import type { User } from './user.ts'

export interface AuthClient {
  // null = not logged in
  identify(authorization: string | undefined, reqId: string): Promise<User | null>
}
