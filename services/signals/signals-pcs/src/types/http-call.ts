// Small JSON-over-HTTP helper used by the clients (see http.ts)
export type HttpCall = <T>(
  service: string,
  url: string,
  opts: { method?: string; body?: unknown; reqId: string; timeoutMs: number; notFoundIsNull?: boolean },
) => Promise<T | null>
