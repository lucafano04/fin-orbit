import type { User } from './types/user.ts'

// type only (erased by Node): the logged-in user, set by the auth hook of the private routes
declare module 'fastify' {
  interface FastifyRequest {
    user: User | null
  }
}
