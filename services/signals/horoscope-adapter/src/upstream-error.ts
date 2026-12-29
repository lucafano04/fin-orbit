// becomes a 502
export class UpstreamError extends Error {
  statusCode = 502
}
