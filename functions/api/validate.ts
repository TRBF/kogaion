// Request validation with zod, reported the way the reference API did: 422 {"error": "validation_error",
// "detail": "<loc>: <msg>; ...", "retry": false}. `loc` names the part (body/query) and the field.
import type { Context } from "hono";
import { z } from "zod";
import { ApiError } from "./errors.ts";

export function validationError(where: string, issues: readonly z.core.$ZodIssue[]): ApiError {
  const detail = issues.map((i) => [where, ...i.path.map(String)].join(".") + ": " + i.message).join("; ");
  return new ApiError(422, "validation_error", detail);
}

export async function jsonBody<T extends z.ZodType>(c: Context<any>, schema: T): Promise<z.output<T>> {
  let raw: unknown;
  try {
    raw = await c.req.json();
  } catch {
    throw new ApiError(422, "validation_error", "body: invalid JSON");
  }
  const r = schema.safeParse(raw);
  if (!r.success) throw validationError("body", r.error.issues);
  return r.data;
}

export function query<T extends z.ZodType>(c: Context<any>, schema: T): z.output<T> {
  const q: Record<string, string> = {};
  for (const [k, v] of new URL(c.req.url).searchParams) if (!(k in q)) q[k] = v;
  const r = schema.safeParse(q);
  if (!r.success) throw validationError("query", r.error.issues);
  return r.data;
}

export { z };
