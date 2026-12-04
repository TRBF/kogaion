// Error shapes of the shared ledger API. Every error body is {"error": <code>, "detail": <text>, "retry": <bool>, ...extra}.
// Mirrors the Python reference the service was ported from (api/errors.py, 2026-12): the lab client
// (scripts/kogaion_sync.py) keys its retry policy on `retry` and `retry_after`.

export class ApiError extends Error {
  status: number;
  code: string;
  detail: string;
  retry: boolean;
  extra: Record<string, unknown>;
  constructor(status: number, code: string, detail = "", retry = false, extra: Record<string, unknown> = {}) {
    super(`${status} ${code}: ${detail}`);
    this.status = status;
    this.code = code;
    this.detail = detail;
    this.retry = retry;
    this.extra = extra;
  }
  body(): Record<string, unknown> {
    return { error: this.code, detail: this.detail, retry: this.retry, ...this.extra };
  }
}

// Postgres rejected a malformed uuid or timestamp the client sent: a 400, not a 500. Only these two SQLSTATEs
// are mapped; any other database error stays a 500, since that signals a real bug rather than a client mistake.
export const DATA_ERROR_SQLSTATES: ReadonlySet<string> = new Set(["22P02", "22007"]); // invalid_text_representation, invalid_datetime_format

export function isDataError(e: unknown): boolean {
  return typeof e === "object" && e !== null && "code" in e && DATA_ERROR_SQLSTATES.has(String((e as { code?: unknown }).code));
}

export const INVALID_ID_BODY = { error: "invalid_id", detail: "malformed id or timestamp", retry: false } as const;
