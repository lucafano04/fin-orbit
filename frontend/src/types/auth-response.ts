import type { User } from './user'

// answer of POST /auth/telegram
export type AuthResponse = { access_token: string; token_type: string; user: User }
