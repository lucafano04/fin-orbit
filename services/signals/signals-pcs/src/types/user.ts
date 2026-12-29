// The logged-in user, as identified by auth-service (GET /me)
export interface User {
  id: string // uuid
  display_name: string
}
