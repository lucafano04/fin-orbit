// nullOn: statuses that return null instead of an error
export type HttpCall = <T>(
  service: string,
  url: string,
  opts: { method?: string; body?: unknown; headers?: Record<string, string>; reqId: string; timeoutMs: number; nullOn?: number[] },
) => Promise<T | null>
