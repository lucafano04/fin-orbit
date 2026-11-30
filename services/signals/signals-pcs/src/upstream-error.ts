// A lower-layer service failed or answered something unusable: surfaces as 502 upstream_error.
export class UpstreamError extends Error {
  statusCode = 502
}
