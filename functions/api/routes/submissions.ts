import { createHash } from "node:crypto";
import { Hono } from "hono";
import { charge, displayName, me, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db, Row } from "../db.ts";
import { ApiError } from "../errors.ts";
import { jsonBody, query, z } from "../validate.ts";
import type { Archive } from "../archive.ts";

export const MAX_BYTES = 3 * 1024 * 1024;
// the lab ledger's status vocabulary, in scripts/ledger.py ORDER (tests/api keeps the two in step)
export const CLAIMED_STATUSES = ["SOLVED_FORMAL", "SOLVED_INFORMAL", "PARTIAL", "UNVERIFIED", "IN_PROGRESS", "OPEN", "CANDIDATE", "PARKED",
  "STALLED", "REJECTED", "KNOWN_RESULT", "ALREADY_SOLVED", "AMBIGUOUS", "SKIPPED"] as const;

const Review = z.object({
  gate: z.enum(["fidelity", "novelty"]),
  verdict: z.string(),
  report: z.string().max(65536),
  citation: z.string().max(2000).nullable().optional(),
});

const UploadQuery = z.object({
  problem_id: z.string(),
  kind: z.enum(["lean", "informal"]),
  claimed_status: z.enum(CLAIMED_STATUSES),
  summary: z.string().default(""),
});

export async function tryAccept(db: Db, sid: string): Promise<boolean> {
  const n = await db.exec(`UPDATE submissions SET accepted_at=now() WHERE id=$1 AND accepted_at IS NULL AND kind='lean'
                           AND build_verdict='pass' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL`, [sid]);
  return n === 1;
}

/** Eligible for an archive PR: accepted lean submission, or informal with both maintainer gates recorded and fidelity not 'fail'. */
export async function markArchivePending(db: Db, sid: string): Promise<boolean> {
  const n = await db.exec(`UPDATE submissions SET archive_state='pending', archive_at=now() WHERE id=$1 AND archive_state IS NULL AND
                           (accepted_at IS NOT NULL OR (kind='informal' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL))`, [sid]);
  return n === 1;
}

/** After any gate that may complete acceptance (a review, or the worker's verdict): mark the row pending and queue the
 *  archive run; also queue it when earlier rows are still waiting for a retry. */
export async function archiveAfterGate(db: Db, sid: string, archive: Archive): Promise<boolean> {
  if ((await markArchivePending(db, sid)) || (await archive.anyDue(db))) return archive.schedule(db);
  return false;
}

export async function publicRow(db: Db, r: Row): Promise<Row> {
  const row: Row = {
    id: String(r.id), problem_id: String(r.problem_id),
    lab: await displayName(db, String(r.lab_id), r.lab_name),
    kind: r.kind, claimed_status: r.claimed_status,
    summary: r.accepted_at ? r.summary : null, // free text is public only after review
    worker_state: r.worker_state, build_verdict: r.build_verdict,
    fidelity_verdict: r.fidelity_verdict, novelty_verdict: r.novelty_verdict,
    accepted_at: r.accepted_at ?? null,
    archive_pr: r.archive_pr, created_at: r.created_at,
  };
  if (r.build_verdict === "pass") {
    // worker-produced from kernel-checked code (unlike the lab's free-text `summary`), so these are
    // safe to expose to any lab role as soon as the build passes, before acceptance.
    const manifest = r.manifest ?? {};
    row.checked_statement = r.checked_statement;
    row.manifest = { theorems: manifest.theorems ?? null, bounded_computation: manifest.bounded_computation ?? null };
    row.axioms = r.axioms;
  }
  return row;
}

// which submissions any lab (and GET /board) may list: accepted ones, and live ones that have not failed a gate
export const PUBLIC_WHERE = `s.accepted_at IS NOT NULL OR (s.worker_state <> 'dead' AND COALESCE(s.build_verdict,'') NOT LIKE 'fail%' AND COALESCE(s.fidelity_verdict,'')<>'fail')`;

export const FULL_FIELDS = `s.id, s.problem_id, s.lab_id, l.name AS lab_name, s.kind, s.claimed_status, s.summary, s.manifest,
                   s.payload_sha256, s.payload_bytes, s.payload_deleted_at,
                   s.lease_until, s.lease_count, s.worker_state, s.build_verdict, s.toolchain, s.checked_statement, s.axioms,
                   left(s.build_log, 65536) AS build_log, s.fidelity_verdict, s.fidelity_report, s.fidelity_at, s.novelty_verdict,
                   s.novelty_citation, s.novelty_report, s.novelty_at, s.accepted_at, s.archive_pr,
                   s.archive_state, s.archive_attempts, s.archive_error, s.archive_at, s.created_at`;

/** The full submission projection (everything but the raw payload bytes): a lab's own submissions, and -- for
 *  GET /submissions -- what maintainers and the worker see for every submission. */
export function fullRow(r: Row): Row {
  const out: Row = { ...r };
  for (const k of ["id", "problem_id", "lab_id"]) out[k] = String(out[k]);
  for (const k of ["lease_until", "fidelity_at", "novelty_at", "accepted_at", "created_at", "payload_deleted_at", "archive_at"]) out[k] = out[k] ?? null;
  delete out.lab_name;
  return out;
}

async function row(db: Db, sid: string, who?: { id: string; role: string }): Promise<Row> {
  // the detail view also carries the log's last 64 KiB: a failing build usually reports at the end
  const r = await db.one(`SELECT ${FULL_FIELDS}, right(s.build_log, 65536) AS build_log_tail
                          FROM submissions s JOIN labs l ON l.id=s.lab_id WHERE s.id=$1`, [sid]);
  if (!r) throw new ApiError(404, "not_found", "submission");
  if (who && who.role === "lab" && who.id !== String(r.lab_id)) return publicRow(db, r);
  return fullRow(r);
}

function parseManifest(header: string | undefined): Record<string, any> | null {
  try {
    const m = JSON.parse(Buffer.from(header ?? "", "base64").toString("utf8"));
    if (typeof m !== "object" || m === null || Array.isArray(m) || !Array.isArray(m.theorems)) return null;
    return m;
  } catch {
    return null;
  }
}

export function submissionsRoutes(db: Db, archive: Archive): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/submissions", requireRole(db, "lab", "maintainer"), async (c) => {
    const q = query(c, UploadQuery);
    // Header-only checks, in the order clients have always seen them; nothing oversize is ever buffered.
    if ((c.req.header("content-type") ?? "").split(";")[0].trim() !== "application/gzip") {
      throw new ApiError(415, "unsupported_media_type", "Content-Type must be application/gzip");
    }
    const manifest = parseManifest(c.req.header("x-manifest"));
    if (!manifest) throw new ApiError(422, "bad_manifest", "X-Manifest must be base64 JSON with a theorems list");
    if (q.kind === "lean" && manifest.theorems.length === 0) throw new ApiError(422, "bad_manifest", "theorems must be non-empty for kind=lean");
    if (q.summary.length > 2000) throw new ApiError(422, "summary_too_long", "summary <= 2000 chars");
    const cl = c.req.header("content-length");
    if (cl === undefined || !/^\d+$/.test(cl)) throw new ApiError(411, "length_required", "Content-Length header is required");
    if (Number(cl) > MAX_BYTES) throw new ApiError(413, "payload_too_large", "gzip payload must be <= 3 MiB");
    const body = Buffer.from(await c.req.arrayBuffer());
    if (body.length > MAX_BYTES) throw new ApiError(413, "payload_too_large", "gzip payload must be <= 3 MiB");
    if (!(await db.one("SELECT 1 AS x FROM problems WHERE id=$1", [q.problem_id]))) throw new ApiError(404, "not_found", "problem");
    const who = me(c);
    await charge(db, who.id, "submissions");
    const ins = await db.one(`INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, summary, manifest, payload, payload_sha256, payload_bytes)
                              VALUES ($1,$2,$3,$4,$5,$6::jsonb,$7,$8,$9) RETURNING id`,
      [q.problem_id, who.id, q.kind, q.claimed_status, q.summary, JSON.stringify(manifest), body, createHash("sha256").update(body).digest("hex"), body.length]);
    return c.json({ submission_id: String(ins!.id) }, 201);
  });

  r.get("/submissions/:sid", requireRole(db, "lab", "maintainer", "worker"), async (c) => c.json(await row(db, c.req.param("sid"), me(c))));

  r.get("/submissions", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const rows = await db.all(`SELECT ${FULL_FIELDS} FROM submissions s JOIN labs l ON l.id=s.lab_id WHERE ${PUBLIC_WHERE} ORDER BY s.created_at DESC LIMIT 500`);
    if (me(c).role === "maintainer" || me(c).role === "worker") return c.json({ submissions: rows.map(fullRow) });
    const out = [];
    for (const x of rows) out.push(await publicRow(db, x));
    return c.json({ submissions: out });
  });

  r.post("/submissions/:sid/review", requireRole(db, "maintainer"), async (c) => {
    const sid = c.req.param("sid");
    const body = await jsonBody(c, Review);
    await row(db, sid);
    if (body.gate === "fidelity") {
      if (!["pass", "partial", "fail"].includes(body.verdict)) throw new ApiError(422, "bad_verdict", "fidelity verdict: pass|partial|fail");
      await db.exec("UPDATE submissions SET fidelity_verdict=$1, fidelity_report=$2, fidelity_at=now() WHERE id=$3", [body.verdict, body.report, sid]);
    } else {
      if (!["new", "independent_reproof", "known"].includes(body.verdict)) throw new ApiError(422, "bad_verdict", "novelty verdict: new|independent_reproof|known");
      await db.exec("UPDATE submissions SET novelty_verdict=$1, novelty_citation=$2, novelty_report=$3, novelty_at=now() WHERE id=$4",
        [body.verdict, body.citation ?? null, body.report, sid]);
    }
    const accepted = await tryAccept(db, sid);
    await archiveAfterGate(db, sid, archive);
    return c.json({ ok: true, accepted });
  });

  return r;
}
