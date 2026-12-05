// a user as auth-service describes it (POST /auth/telegram, GET /auth/me)
export type User = { id: string; display_name: string; username: string | null; avatar_url: string | null; created_at: string }
