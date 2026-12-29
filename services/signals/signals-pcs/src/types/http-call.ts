// Small JSON-over-HTTP helper used by the clients (see http.ts).
// `nullOn`: statuses that answer null instead of an error (404 = cache miss, 401 = not logged in).
// A 204 answers null as well (no content).
export type HttpCall = <T>(
  service: string,
  url: string,
  opts: { method?: string; body?: unknown; headers?: Record<string, string>; reqId: string; timeoutMs: number; nullOn?: number[] },
) => Promise<T | null>
