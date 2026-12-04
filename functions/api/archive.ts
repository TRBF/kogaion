// Archive bot: turns an accepted lean submission (or a twice-reviewed informal one) into a pull request.
// Runs inside the API after the response (waitUntil) when a review completes the third gate; failed rows are
// retried from the next review call or /health probe.
//
// Layout: everything a submission contributes -- its filtered payload (`lean/`, `writeup.tex`, ...), the two review
// records (`review/fidelity.md`, `review/novelty.md`) and the gate record (`verification-shared.md`) -- goes under
// `problems/<slug>/submissions/<id6>/`, always as additions, so a second accepted submission for the same slug never
// touches the first one's files. At the top level the bot writes `problems/<slug>/statement.md`, `writeup.tex` (a copy
// of the submission's) and `verification-shared.md` (a pointer into `submissions/`) ONLY when they are absent on
// `main`, so `scripts/lint_ledger.py` passes for a new slug; `scripts/check_archive_pr.py` enforces exactly this shape
// (its copy of the constants below is kept in step by tests/test_check_archive_pr.py).
//
// Design note on conflicts: every archive PR appends one line to ledger.jsonl on top of whatever is on `main` at the
// moment the PR's branch was built (`openArchivePr` reads main once, via `baseSha`). Two archive PRs open at the same
// time each append their own line on top of the *same* base content, so once one of them merges the other goes into
// merge conflict. Per-submission directories never collide with each other (a directory already on main for this
// `<id6>` is refused outright). A re-run of `openArchivePr` for the conflicting submission -- which force-updates the
// branch via `pushBranch` and so rebuilds the tree from the now-current `main` -- is what rebuilds a conflicting PR.
import type { Db, Row } from "./db.ts";
import { PayloadError, extractStrict } from "./extractor.ts";
import { GitHubClient, GitHubError } from "./github.ts";
import type { GitHubApp } from "./github.ts";

export const ARCHIVE_ALLOWLIST: readonly string[] = [".md", ".tex", ".lean", ".py", ".sage", ".txt", ".json", ".csv", ".toml", ".bib", ".drat", ".cnf"];
export const ARCHIVE_MAX_BYTES = 2 * 1024 * 1024;
export const MAX_ATTEMPTS = 5;
export const SLUG_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
export const LABEL_BOT = "bot";
export const LABEL_INFORMAL = "informal";
export const BASE_BRANCH = "main";
export const STALE_OPENING = "10 minutes"; // an 'opening' row older than this is a crashed attempt and may be retried
// A row is due for an archive attempt when: it is freshly 'pending'; or it is 'opening' but stale (a crashed
// attempt); or it is 'failed' and its exponential backoff has elapsed (5, 10, 20, 40 minutes for attempts
// 1, 2, 3, 4 -- archive_attempts is incremented before the row can go 'failed', so attempts-1 starts at 0).
// One fragment, used by runPending, /health's pre-check and archiveAfterGate's retry probe, so a row that
// is not due is never the reason GitHub gets called -- not from a hammered /health, not from a retry loop.
export const ARCHIVE_DUE_SQL = `(archive_state='pending' OR ` +
  `(archive_state='opening' AND archive_at < now() - interval '${STALE_OPENING}') OR ` +
  `(archive_state='failed' AND archive_at < now() - (interval '5 minutes' * power(2, greatest(archive_attempts - 1, 0)))))`;
// paths the bot writes itself; a payload file at one of these is dropped so a lab cannot forge a review or the statement
export const RESERVED_FILES: ReadonlySet<string> = new Set(["statement.md", "verification-shared.md"]);
export const RESERVED_DIRS: readonly string[] = ["review/", "submissions/"];
export const SUBMISSIONS_DIR = "submissions";
// top-level problems/<slug>/ files an archive PR may add, and only when main lacks them (lint_ledger's minimum for a result)
export const TOP_LEVEL_FILES: readonly string[] = ["statement.md", "writeup.tex", "verification-shared.md"];
export const UNTRUSTED_MAX = 2000;

export class ArchiveError extends Error {}

export function labTag(labId: unknown): string { return `lab-${String(labId).replace(/-/g, "").slice(0, 6)}`; }
export function id6(sid: unknown): string { return String(sid).replace(/-/g, "").slice(0, 6); }
export function branchName(slug: string, sid: unknown): string { return `bot/${slug}-${id6(sid)}`; }
export function submissionDir(slug: string, sid: unknown): string { return `problems/${slug}/${SUBMISSIONS_DIR}/${id6(sid)}`; }

export function filterPayload(payload: Uint8Array, labSlug: string): Record<string, Buffer> {
  let files: Record<string, Buffer>;
  try {
    files = extractStrict(payload, labSlug);
  } catch (e) {
    if (e instanceof PayloadError) throw new ArchiveError(`payload: ${e.message}`);
    throw e;
  }
  const keep: Record<string, Buffer> = {};
  for (const [p, b] of Object.entries(files)) {
    const lower = p.toLowerCase();
    if (ARCHIVE_ALLOWLIST.some((ext) => p.endsWith(ext)) && !RESERVED_FILES.has(lower) && !RESERVED_DIRS.some((d) => lower.startsWith(d))) keep[p] = b;
  }
  const total = Object.values(keep).reduce((n, b) => n + b.length, 0);
  if (total > ARCHIVE_MAX_BYTES) throw new ArchiveError(`archive content ${total} bytes exceeds ${ARCHIVE_MAX_BYTES}`);
  return keep;
}

export function statusFor(sub: Row): string {
  if (sub.kind !== "lean" || !sub.accepted_at) return "UNVERIFIED";
  if (sub.novelty_verdict === "known") return "KNOWN_RESULT";
  if (sub.fidelity_verdict === "partial") return "PARTIAL";
  return "SOLVED_FORMAL";
}

/** Python's repr() of a list of strings, which is how the reference wrote axioms into ledger lines and reports. */
export function pyList(xs: unknown): string {
  if (!Array.isArray(xs)) return String(xs ?? "None");
  return "[" + xs.map((x) => (typeof x === "string" ? `'${x.replace(/\\/g, "\\\\").replace(/'/g, "\\'")}'` : String(x))).join(", ") + "]";
}

function nowIso(d = new Date()): string {
  return d.toISOString().replace(/\.\d{3}Z$/, "+00:00");
}

export function ledgerLine(sub: Row, problem: Row, now?: Date): Row {
  const theorems = ((sub.manifest?.theorems ?? []) as string[]).join(", ");
  let lean: string, level: string;
  if (sub.kind === "lean") {
    lean = sub.fidelity_verdict === "partial" ? "partial" : "yes";
    level = `shared ledger: Lean kernel build ${sub.build_verdict} (${sub.toolchain}; axioms ${pyList(sub.axioms)}); ` +
      `fidelity ${sub.fidelity_verdict}; novelty ${sub.novelty_verdict}; theorems: ${theorems}`;
  } else {
    lean = "none";
    level = `shared ledger: informal submission, not kernel-checked; fidelity ${sub.fidelity_verdict}; novelty ${sub.novelty_verdict}`;
  }
  return {
    slug: problem.canonical_slug, status: statusFor(sub), title: problem.title || problem.canonical_slug,
    result_summary: sub.summary || `accepted via the shared ledger: ${theorems || sub.kind}`,
    verification_level: level, lean, novelty: sub.novelty_verdict, submitted_by: labTag(sub.lab_id),
    submission_id: String(sub.id), t: nowIso(now),
  };
}

/** Submitter prose for a Markdown body: one line, no backticks of its own, inside a single inline code span, so it
 *  can render no headings, links, images, HTML or @mentions. */
export function untrusted(text: unknown, limit = UNTRUSTED_MAX): string {
  let flat = String(text ?? "").split(/[\s\u0085\u001c-\u001f]+/).filter(Boolean).join(" ").replace(/`/g, "'"); // Python str.split() whitespace
  if (flat.length > limit) flat = flat.slice(0, limit) + " [truncated]";
  return flat ? `\`${flat}\`` : "`(empty)`";
}

/** A fenced code block whose fence is longer than any backtick run in `text`, so the text cannot close it. */
export function fence(text: string, lang = ""): string[] {
  const runs = text.match(/`+/g) ?? [];
  const f = "`".repeat(Math.max(3, Math.max(0, ...runs.map((r) => r.length)) + 1));
  return [f + lang, text, f];
}

const fmt = (ts: unknown) => (ts ? String(ts) : "");

export function reviewFiles(sub: Row, problem: Row): Record<string, string> {
  const who = labTag(sub.lab_id);
  const fidelity = [`# Fidelity review (gate 2) for submission ${sub.id}`, "", `Verdict: **${sub.fidelity_verdict}** (${fmt(sub.fidelity_at)}); submitted by ${who}.`, "",
    sub.fidelity_report || "(no report text)", ""].join("\n");
  const novelty = [`# Novelty review (gate 3) for submission ${sub.id}`, "", `Verdict: **${sub.novelty_verdict}** (${fmt(sub.novelty_at)}).`,
    `Citation: ${sub.novelty_citation || "(none)"}`, "", sub.novelty_report || "(no report text)", ""].join("\n");
  let verification = ["# Verification via the shared ledger", "", `Submission \`${sub.id}\` by \`${who}\` for \`${problem.canonical_slug}\`, kind \`${sub.kind}\`.`, "",
    "| gate | verdict |", "|---|---|", `| 1 build (worker, kernel-checked) | \`${sub.build_verdict ?? "None"}\` |`,
    `| 2 fidelity (maintainer) | \`${sub.fidelity_verdict}\` ([report](review/fidelity.md)) |`,
    `| 3 novelty (maintainer) | \`${sub.novelty_verdict}\` ([report](review/novelty.md)) |`, ""];
  if (sub.kind === "lean") {
    verification = verification.concat([`Toolchain: \`${sub.toolchain ?? "None"}\`. Axioms: \`${pyList(sub.axioms)}\`. Manifest theorems: \`${pyList(sub.manifest?.theorems)}\`.`, "",
      "Checked statement (the worker's own `#check` output, verbatim):", ""], fence(sub.checked_statement || "(empty)", "lean"), [""]);
  } else {
    verification = verification.concat(["Informal submission: no kernel check. Status stays UNVERIFIED until a maintainer verifies by hand.", ""]);
  }
  return { "review/fidelity.md": fidelity, "review/novelty.md": novelty, "verification-shared.md": verification.join("\n") };
}

export function verificationPointer(slug: string, sid: unknown): string {
  return ["# Verification via the shared ledger", "",
    `Each accepted shared-ledger submission for \`${slug}\` keeps its own gate record, reviews and files under`,
    `\`problems/${slug}/${SUBMISSIONS_DIR}/<id6>/\`. The first one archived is`,
    `[\`${SUBMISSIONS_DIR}/${id6(sid)}/verification-shared.md\`](${SUBMISSIONS_DIR}/${id6(sid)}/verification-shared.md);`,
    "the `submission_id` field of each ledger line names the rest.", ""].join("\n");
}

export function statementMd(problem: Row): string {
  const src = problem.source_citation + (problem.source_url ? ` (${problem.source_url})` : "");
  const quoted = "> " + String(problem.statement_verbatim).replace(/\n/g, "\n> ");
  return `# ${problem.title || problem.canonical_slug}\n\n**Source:** ${src}\n\n**Statement (verbatim):**\n\n${quoted}\n\nWritten by the shared-ledger archive bot from the problem row.\n`;
}

export function prTitle(sub: Row, problem: Row): string {
  return `archive: ${problem.canonical_slug} (${statusFor(sub)}) from ${labTag(sub.lab_id)}`;
}

/** The exact first line every bot-authored PR body starts with. `openOrFindPull` uses this -- and only this, matched
 *  against the first line alone -- to decide whether an existing open PR belongs to `sid`. It must not fall back to
 *  searching the whole body, because the body also carries the submitting lab's untrusted `summary`: a lab could plant
 *  the text `submission <some-uuid>` inside its own summary, and a later, unrelated submission that collides on the
 *  truncated branch name would then be free to adopt that PR. The marker line is written only by this module. */
export function prMarker(sid: unknown): string {
  return `<!-- kogaion-archive submission ${sid} -->`;
}

export function prBody(sub: Row, problem: Row, files: Record<string, Uint8Array>, line: Row): string {
  let out = [prMarker(sub.id), "",
    `Automated archive PR for shared-ledger submission \`${sub.id}\` (${sub.kind}) by \`${labTag(sub.lab_id)}\`.`, "",
    `- problem: \`${problem.canonical_slug}\`: ${untrusted(problem.title, 300)}`, `- source: ${untrusted(problem.source_citation, 500)}`,
    `- gates: build \`${sub.build_verdict ?? "None"}\`, fidelity \`${sub.fidelity_verdict}\`, novelty \`${sub.novelty_verdict}\`` +
      (sub.novelty_citation ? ` (${untrusted(sub.novelty_citation, 500)})` : ""),
    `- toolchain \`${sub.toolchain ?? "None"}\`; axioms \`${pyList(sub.axioms)}\``, `- ledger line: status \`${line.status}\`, lean \`${line.lean}\``, ""];
  out = out.concat(["Submitter's summary (untrusted text from the submitting lab, flattened to one line):", "", untrusted(sub.summary), ""]);
  if (sub.checked_statement) out = out.concat(["Checked statement (worker `#check` output, verbatim):", ""], fence(String(sub.checked_statement).slice(0, 20000), "lean"), [""]);
  out = out.concat(["Files:", ""], Object.keys(files).sort().map((p) => `- \`${p}\` (${files[p].length} bytes)`), [""]);
  if (sub.kind === "informal") {
    out = out.concat(["**Informal submission: never auto-merged.** A maintainer merges by hand after verifying, or closes.", ""]);
  } else {
    out = out.concat(["Auto-merges once the veto window has passed with green CI and no `veto` label (`.github/workflows/archive-merge.yml`, `scripts/archive_merge.py`).",
      "To veto: add the label `veto` or close this PR.", ""]);
  }
  out = out.concat(["If `scripts/lint_ledger.py` fails here, the payload lacked a file the ledger rules require (for example `writeup.tex`): ask the submitting lab, or close.", ""]);
  return out.join("\n");
}

async function load(db: Db, sid: string): Promise<[Row, Row | null]> {
  const sub = await db.one(`SELECT id, problem_id, lab_id, kind, summary, manifest, payload, build_verdict, toolchain, checked_statement, axioms,
                                   fidelity_verdict, fidelity_report, fidelity_at, novelty_verdict, novelty_citation, novelty_report, novelty_at, accepted_at,
                                   archive_state, archive_pr
                            FROM submissions WHERE id=$1`, [sid]);
  if (!sub) throw new ArchiveError("submission not found");
  if (sub.archive_state === "opened" && sub.archive_pr) return [sub, null];
  if (sub.payload === null) throw new ArchiveError("payload has been deleted");
  const problem = await db.one("SELECT id, canonical_slug, title, statement_verbatim, source_citation, source_url FROM problems WHERE id=$1", [sub.problem_id]);
  return [sub, problem];
}

export async function openArchivePr(db: Db, gh: GitHubClient, sid: string): Promise<string> {
  const [sub, problem] = await load(db, sid);
  if (problem === null) return sub.archive_pr; // already opened: idempotent, no GitHub calls
  const slug: string = problem.canonical_slug;
  if (!SLUG_RE.test(slug)) throw new ArchiveError(`canonical slug ${JSON.stringify(slug)} is not archivable`);
  const payloadFiles = filterPayload(Buffer.from(sub.payload), String(sub.manifest?.slug || slug));
  const sdir = submissionDir(slug, sub.id);
  const files: Record<string, Uint8Array> = {};
  for (const [p, b] of Object.entries(payloadFiles)) files[`${sdir}/${p}`] = b;
  for (const [p, text] of Object.entries(reviewFiles(sub, problem))) files[`${sdir}/${p}`] = Buffer.from(text, "utf8");
  const baseSha = await gh.branchSha(BASE_BRANCH);
  const baseTree = await gh.commitTree(baseSha);
  if ((await gh.getFile(`${sdir}/verification-shared.md`, baseSha)) !== null) throw new ArchiveError("submission directory collision"); // another submission sharing these 6 hex characters
  const top: Record<string, Uint8Array | undefined> = {
    "statement.md": Buffer.from(statementMd(problem), "utf8"), "writeup.tex": payloadFiles["writeup.tex"],
    "verification-shared.md": Buffer.from(verificationPointer(slug, sub.id), "utf8"),
  };
  for (const name of TOP_LEVEL_FILES) {
    const path = `problems/${slug}/${name}`;
    if (top[name] !== undefined && (await gh.getFile(path, baseSha)) === null) files[path] = top[name]!;
  }
  let ledger = (await gh.getFile("ledger.jsonl", baseSha)) ?? Buffer.alloc(0);
  if (ledger.length && ledger[ledger.length - 1] !== 0x0a) ledger = Buffer.concat([ledger, Buffer.from("\n")]);
  const line = ledgerLine(sub, problem);
  // ASCII-only JSON so U+2028/U+0085 -- which some JSON Lines readers treat as a line break -- are escaped to \uXXXX
  // rather than appended raw; every ledger line stays exactly one physical line.
  files["ledger.jsonl"] = Buffer.concat([ledger, Buffer.from(asciiJson(line) + "\n", "utf8")]);
  const entries = [];
  for (const p of Object.keys(files).sort()) entries.push({ path: p, mode: "100644", type: "blob", sha: await gh.createBlob(files[p]) });
  const tree = await gh.createTree(baseTree, entries);
  const commit = await gh.createCommit(`${prTitle(sub, problem)}\n\nsubmission ${sub.id}\n`, tree, baseSha);
  const branch = branchName(slug, sub.id);
  await pushBranch(gh, branch, commit, sub.id);
  const pr = await openOrFindPull(gh, branch, prTitle(sub, problem), prBody(sub, problem, files, line), sub.id);
  await gh.addLabels(pr.number, [LABEL_BOT].concat(sub.kind === "informal" ? [LABEL_INFORMAL] : []));
  return pr.html_url;
}

/** JSON with Python's json.dumps defaults: ", " and ": " separators, every non-ASCII character escaped to \uXXXX. */
export function asciiJson(v: unknown): string {
  if (v === null || v === undefined) return "null";
  if (typeof v === "string") return JSON.stringify(v).replace(/[\u0080-\uffff]/g, (ch) => "\\u" + ch.charCodeAt(0).toString(16).padStart(4, "0"));
  if (typeof v === "number" || typeof v === "boolean") return JSON.stringify(v);
  if (Array.isArray(v)) return "[" + v.map(asciiJson).join(", ") + "]";
  return "{" + Object.entries(v as Record<string, unknown>).map(([k, x]) => `${asciiJson(k)}: ${asciiJson(x)}`).join(", ") + "}";
}

/** True when `text` (a commit message written by this module, via createCommit) marks itself as belonging to
 *  submission `sid`, allowing for the backtick the bot itself wraps ids in. `branchName` truncates the id to 6 hex
 *  characters, so two different submissions can share a branch name; this is what tells a legitimate retry apart from
 *  that collision. Only used by `pushBranch`: a commit message is never submitter-controlled text. */
export function belongsToSubmission(sid: unknown, text: unknown): boolean {
  const esc = String(sid).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`submission\\s*\`?${esc}\`?`).test(String(text ?? ""));
}

/** A retry after a crash may find the branch already pushed: point it at the fresh commit. But the branch name is only
 *  the slug plus 6 hex characters of the id, so a different submission could legitimately already own it;
 *  force-updating that branch would silently discard someone else's commit. Refuse instead. */
async function pushBranch(gh: GitHubClient, branch: string, commit: string, sid: unknown): Promise<void> {
  try {
    await gh.createBranch(branch, commit);
  } catch (e) {
    if (!(e instanceof GitHubError) || e.status !== 422) throw e;
    const existingSha = await gh.branchSha(branch);
    const existingMessage = (await gh.call("GET", `/repos/${gh.repo}/git/commits/${existingSha}`))?.message;
    if (!belongsToSubmission(sid, existingMessage)) throw new ArchiveError("branch name collision");
    await gh.updateRef(branch, commit, true);
  }
}

/** A retry after a crash may find the PR already open for this branch: reuse it. Unlike `pushBranch`'s commit-message
 *  check, this must not search the whole PR body for `submission <sid>` -- the body embeds the submitting lab's
 *  untrusted `summary`. Instead, only the body's FIRST LINE is checked, and only for an exact match against the
 *  bot-authored marker (`prMarker`), which submitter text can never produce. */
export async function openOrFindPull(gh: Pick<GitHubClient, "createPull" | "listPulls" | "repo">, branch: string, title: string, body: string, sid: unknown): Promise<Row> {
  try {
    return await gh.createPull(title, branch, BASE_BRANCH, body);
  } catch (e) {
    if (!(e instanceof GitHubError) || e.status !== 422) throw e;
    const owner = gh.repo.split("/", 1)[0];
    const marker = prMarker(sid);
    for (const pr of await gh.listPulls("open", `${owner}:${branch}`)) {
      if (pr?.head?.ref === branch) {
        const firstLine = String(pr.body ?? "").split("\n", 1)[0];
        if (firstLine !== marker) throw new ArchiveError("branch name collision");
        return pr;
      }
    }
    throw e;
  }
}

/** Open PRs for up to `limit` eligible rows; a row is tried at most once per call. */
export async function runPending(db: Db, gh: GitHubClient, limit = 5): Promise<[string, string][]> {
  const done: [string, string][] = [];
  const seen: string[] = [];
  for (let i = 0; i < limit; i++) {
    const row = await db.one(`UPDATE submissions SET archive_state='opening', archive_attempts=archive_attempts+1, archive_at=now()
                              WHERE id = (SELECT id FROM submissions
                                          WHERE ${ARCHIVE_DUE_SQL}
                                            AND archive_attempts < $1 AND NOT (id = ANY($2::uuid[]))
                                          ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
                              RETURNING id`, [MAX_ATTEMPTS, seen]);
    if (!row) break;
    const sid = String(row.id);
    seen.push(sid);
    try {
      const url = await openArchivePr(db, gh, sid);
      await db.exec("UPDATE submissions SET archive_state='opened', archive_pr=$1, archive_error=NULL, archive_at=now() WHERE id=$2", [url, sid]);
      done.push([sid, url]);
    } catch (e: any) { // any failure is recorded on the row and retried later
      const msg = e instanceof Error ? e.message : String(e);
      console.warn(`archive PR for submission ${sid} failed (${e?.constructor?.name ?? "Error"})`);
      await db.exec("UPDATE submissions SET archive_state='failed', archive_error=$1, archive_at=now() WHERE id=$2", [msg.slice(0, 2000), sid]);
      done.push([sid, `failed: ${msg}`]);
    }
  }
  return done;
}

export type Background = (p: Promise<unknown>) => void;

/** The archive service as the routes see it: whether a GitHub App is configured, how to queue a run after the
 *  response, and the due-row probes. `background` is waitUntil on Neon; tests collect the promises instead. */
export class Archive {
  github: GitHubApp | { client(): GitHubClient } | null;
  background: Background;
  constructor(github: GitHubApp | { client(): GitHubClient } | null, background: Background) {
    this.github = github;
    this.background = background;
  }

  async countDue(db: Db): Promise<number> {
    const r = await db.one(`SELECT count(*) AS n FROM submissions WHERE ${ARCHIVE_DUE_SQL} AND archive_attempts < $1`, [MAX_ATTEMPTS]);
    return Number(r!.n);
  }

  async anyDue(db: Db): Promise<boolean> {
    return (await db.one(`SELECT 1 AS x FROM submissions WHERE ${ARCHIVE_DUE_SQL} AND archive_attempts < $1 LIMIT 1`, [MAX_ATTEMPTS])) !== null;
  }

  /** Queue runPending after the current response. Returns false when no GitHub App is configured. */
  schedule(db: Db): boolean {
    if (this.github === null) return false;
    this.background(runSafely(db, this.github));
    return true;
  }
}

/** The background task body: never rejects. Only the exception type is logged, never its text, which could in
 *  principle quote a credential. */
export async function runSafely(db: Db, app: { client(): GitHubClient }): Promise<[string, string][]> {
  try {
    return await runPending(db, app.client());
  } catch (e: any) {
    console.warn(`archive background run failed (${e?.constructor?.name ?? "Error"})`);
    return [];
  }
}
