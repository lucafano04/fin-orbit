import type { User } from './types/user.ts'

// set by the auth hook of the private routes
declare module 'fastify' {
  interface FastifyRequest {
    user: User | null
  }
}
