// The horoscope source failed or answered something we cannot use: surfaces as 502 upstream_error.
export class UpstreamError extends Error {
  statusCode = 502
}
