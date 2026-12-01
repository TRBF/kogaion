"""Archive bot: turns an accepted lean submission (or a twice-reviewed informal one) into a pull request.
Runs inside the API as a background task started by the review that completes the third gate; failed rows are
retried from the next review call or /health probe. Imports nothing from FastAPI so scripts/ can reuse the constants."""
import json, logging, re
from datetime import datetime, timezone
from worker.extractor import PayloadError, extract_strict
from .github_client import GitHubClient, GitHubError

log = logging.getLogger("kogaion.archive")

ARCHIVE_ALLOWLIST = {".md", ".tex", ".lean", ".py", ".sage", ".txt", ".json", ".csv", ".toml", ".bib", ".drat", ".cnf"}
ARCHIVE_MAX_BYTES = 2 * 1024 * 1024
MAX_ATTEMPTS = 5
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LABEL_BOT, LABEL_INFORMAL = "bot", "informal"
BASE_BRANCH = "main"
STALE_OPENING = "10 minutes"   # an 'opening' row older than this is a crashed attempt and may be retried
# paths the bot writes itself; a payload file at one of these is dropped so a lab cannot forge a review or the statement
RESERVED_FILES = {"statement.md", "verification-shared.md"}
RESERVED_DIRS = ("review/",)
UNTRUSTED_MAX = 2000

class ArchiveError(Exception):
    pass

def lab_tag(lab_id) -> str:
    return f"lab-{str(lab_id).replace('-', '')[:6]}"

def branch_name(slug: str, sid) -> str:
    return f"bot/{slug}-{str(sid).replace('-', '')[:6]}"

def filter_payload(payload: bytes, lab_slug: str) -> dict[str, bytes]:
    try:
        files = extract_strict(payload, lab_slug)
    except PayloadError as e:
        raise ArchiveError(f"payload: {e}")
    keep = {p: b for p, b in files.items() if any(p.endswith(ext) for ext in ARCHIVE_ALLOWLIST)
            and p not in RESERVED_FILES and not p.startswith(RESERVED_DIRS)}
    total = sum(len(b) for b in keep.values())
    if total > ARCHIVE_MAX_BYTES:
        raise ArchiveError(f"archive content {total} bytes exceeds {ARCHIVE_MAX_BYTES}")
    return keep

def status_for(sub) -> str:
    if sub["kind"] != "lean" or not sub.get("accepted_at"):
        return "UNVERIFIED"
    if sub["novelty_verdict"] == "known":
        return "KNOWN_RESULT"
    if sub["fidelity_verdict"] == "partial":
        return "PARTIAL"
    return "SOLVED_FORMAL"

def ledger_line(sub, problem, now=None) -> dict:
    now = now or datetime.now(timezone.utc)
    theorems = ", ".join(sub["manifest"].get("theorems", []))
    if sub["kind"] == "lean":
        lean = "partial" if sub["fidelity_verdict"] == "partial" else "yes"
        level = (f"shared ledger: build {sub['build_verdict']} ({sub['toolchain']}; axioms {sub['axioms']}); "
                 f"fidelity {sub['fidelity_verdict']}; novelty {sub['novelty_verdict']}; theorems: {theorems}")
    else:
        lean = "none"
        level = f"shared ledger: informal submission, not kernel-checked; fidelity {sub['fidelity_verdict']}; novelty {sub['novelty_verdict']}"
    return {"slug": problem["canonical_slug"], "status": status_for(sub), "title": problem.get("title") or problem["canonical_slug"],
            "result_summary": sub.get("summary") or f"accepted via the shared ledger: {theorems or sub['kind']}",
            "verification_level": level, "lean": lean, "novelty": sub["novelty_verdict"], "submitted_by": lab_tag(sub["lab_id"]),
            "submission_id": str(sub["id"]), "t": now.isoformat(timespec="seconds")}

def _untrusted(text, limit=UNTRUSTED_MAX) -> str:
    """Submitter prose for a Markdown body: one line, no backticks of its own, inside a single inline code span,
    so it can render no headings, links, images, HTML or @mentions."""
    flat = " ".join(str(text or "").split()).replace("`", "'")
    if len(flat) > limit:
        flat = flat[:limit] + " [truncated]"
    return f"`{flat}`" if flat else "`(empty)`"

def _fence(text, lang="") -> list[str]:
    """A fenced code block whose fence is longer than any backtick run in `text`, so the text cannot close it."""
    runs = re.findall(r"`+", text)
    fence = "`" * max(3, max((len(r) for r in runs), default=0) + 1)
    return [fence + lang, text, fence]

def _fmt(ts):
    return ts.isoformat() if hasattr(ts, "isoformat") else (ts or "")

def review_files(sub, problem) -> dict[str, str]:
    who = lab_tag(sub["lab_id"])
    fidelity = "\n".join([f"# Fidelity review (gate 2) for submission {sub['id']}", "", f"Verdict: **{sub['fidelity_verdict']}** ({_fmt(sub.get('fidelity_at'))}); submitted by {who}.", "",
                          sub.get("fidelity_report") or "(no report text)", ""])
    novelty = "\n".join([f"# Novelty review (gate 3) for submission {sub['id']}", "", f"Verdict: **{sub['novelty_verdict']}** ({_fmt(sub.get('novelty_at'))}).",
                         f"Citation: {sub.get('novelty_citation') or '(none)'}", "", sub.get("novelty_report") or "(no report text)", ""])
    verification = ["# Verification via the shared ledger", "", f"Submission `{sub['id']}` by `{who}` for `{problem['canonical_slug']}`, kind `{sub['kind']}`.", "",
                    "| gate | verdict |", "|---|---|", f"| 1 build (worker, kernel-checked) | `{sub.get('build_verdict')}` |",
                    f"| 2 fidelity (maintainer) | `{sub['fidelity_verdict']}` ([report](review/fidelity.md)) |",
                    f"| 3 novelty (maintainer) | `{sub['novelty_verdict']}` ([report](review/novelty.md)) |", ""]
    if sub["kind"] == "lean":
        verification += [f"Toolchain: `{sub.get('toolchain')}`. Axioms: `{sub.get('axioms')}`. Manifest theorems: `{sub['manifest'].get('theorems')}`.", "",
                         "Checked statement (the worker's own `#check` output, verbatim):", ""] + _fence(sub.get("checked_statement") or "(empty)", "lean") + [""]
    else:
        verification += ["Informal submission: no kernel check. Status stays UNVERIFIED until a maintainer verifies by hand.", ""]
    return {"review/fidelity.md": fidelity, "review/novelty.md": novelty, "verification-shared.md": "\n".join(verification)}

def statement_md(problem) -> str:
    src = problem["source_citation"] + (f" ({problem['source_url']})" if problem.get("source_url") else "")
    quoted = "> " + problem["statement_verbatim"].replace("\n", "\n> ")
    return f"# {problem.get('title') or problem['canonical_slug']}\n\n**Source:** {src}\n\n**Statement (verbatim):**\n\n{quoted}\n\nWritten by the shared-ledger archive bot from the problem row.\n"

def pr_title(sub, problem) -> str:
    return f"archive: {problem['canonical_slug']} ({status_for(sub)}) from {lab_tag(sub['lab_id'])}"

def pr_body(sub, problem, files: dict[str, bytes], line: dict) -> str:
    out = [f"Automated archive PR for shared-ledger submission `{sub['id']}` ({sub['kind']}) by `{lab_tag(sub['lab_id'])}`.", "",
           f"- problem: `{problem['canonical_slug']}`: {_untrusted(problem.get('title'), 300)}", f"- source: {_untrusted(problem.get('source_citation'), 500)}",
           f"- gates: build `{sub.get('build_verdict')}`, fidelity `{sub['fidelity_verdict']}`, novelty `{sub['novelty_verdict']}`"
           + (f" ({_untrusted(sub['novelty_citation'], 500)})" if sub.get("novelty_citation") else ""),
           f"- toolchain `{sub.get('toolchain')}`; axioms `{sub.get('axioms')}`", f"- ledger line: status `{line['status']}`, lean `{line['lean']}`", ""]
    out += ["Submitter's summary (untrusted text from the submitting lab, flattened to one line):", "", _untrusted(sub.get("summary")), ""]
    if sub.get("checked_statement"):
        out += ["Checked statement (worker `#check` output, verbatim):", ""] + _fence(sub["checked_statement"][:20000], "lean") + [""]
    out += ["Files:", ""] + [f"- `{p}` ({len(b)} bytes)" for p, b in sorted(files.items())] + [""]
    if sub["kind"] == "informal":
        out += ["**Informal submission: never auto-merged.** A maintainer merges by hand after verifying, or closes.", ""]
    else:
        out += ["Auto-merges once the veto window has passed with green CI and no `veto` label (`.github/workflows/archive-merge.yml`, `scripts/archive_merge.py`).",
                "To veto: add the label `veto` or close this PR.", ""]
    out += ["If `scripts/lint_ledger.py` fails here, the payload lacked a file the ledger rules require (for example `writeup.tex`): ask the submitting lab, or close.", ""]
    return "\n".join(out)

def _load(db, sid):
    sub = db.one("""SELECT id, problem_id, lab_id, kind, summary, manifest, payload, build_verdict, toolchain, checked_statement, axioms,
                           fidelity_verdict, fidelity_report, fidelity_at, novelty_verdict, novelty_citation, novelty_report, novelty_at, accepted_at,
                           archive_state, archive_pr
                    FROM submissions WHERE id=%s""", (sid,))
    if not sub:
        raise ArchiveError("submission not found")
    if sub["archive_state"] == "opened" and sub["archive_pr"]:
        return sub, None
    if sub["payload"] is None:
        raise ArchiveError("payload has been deleted")
    problem = db.one("SELECT id, canonical_slug, title, statement_verbatim, source_citation, source_url FROM problems WHERE id=%s", (sub["problem_id"],))
    return sub, problem

def open_archive_pr(db, gh: GitHubClient, sid) -> str:
    sub, problem = _load(db, sid)
    if problem is None:   # already opened: idempotent, no GitHub calls
        return sub["archive_pr"]
    slug = problem["canonical_slug"]
    if not SLUG_RE.match(slug):
        raise ArchiveError(f"canonical slug {slug!r} is not archivable")
    payload_files = filter_payload(bytes(sub["payload"]), str(sub["manifest"].get("slug") or slug))
    files = {f"problems/{slug}/{p}": b for p, b in payload_files.items()}
    for p, text in review_files(sub, problem).items():
        files[f"problems/{slug}/{p}"] = text.encode()
    base_sha = gh.branch_sha(BASE_BRANCH)
    base_tree = gh.commit_tree(base_sha)
    stmt = f"problems/{slug}/statement.md"
    if stmt not in files and gh.get_file(stmt, base_sha) is None:
        files[stmt] = statement_md(problem).encode()
    ledger = gh.get_file("ledger.jsonl", base_sha) or b""
    if ledger and not ledger.endswith(b"\n"):
        ledger += b"\n"
    line = ledger_line(sub, problem)
    files["ledger.jsonl"] = ledger + (json.dumps(line, ensure_ascii=False) + "\n").encode()
    entries = [{"path": p, "mode": "100644", "type": "blob", "sha": gh.create_blob(b)} for p, b in sorted(files.items())]
    tree = gh.create_tree(base_tree, entries)
    commit = gh.create_commit(f"{pr_title(sub, problem)}\n\nsubmission {sub['id']}\n", tree, base_sha)
    branch = branch_name(slug, sub["id"])
    _push_branch(gh, branch, commit)
    pr = _open_or_find_pull(gh, branch, pr_title(sub, problem), pr_body(sub, problem, files, line))
    gh.add_labels(pr["number"], [LABEL_BOT] + ([LABEL_INFORMAL] if sub["kind"] == "informal" else []))
    return pr["html_url"]

def _push_branch(gh, branch, commit):
    """A retry after a crash may find the branch already pushed: point it at the fresh commit."""
    try:
        gh.create_branch(branch, commit)
    except GitHubError as e:
        if e.status != 422:
            raise
        gh.update_ref(branch, commit, force=True)

def _open_or_find_pull(gh, branch, title, body) -> dict:
    """A retry after a crash may find the PR already open for this branch: reuse it."""
    try:
        return gh.create_pull(title, branch, BASE_BRANCH, body)
    except GitHubError as e:
        if e.status != 422:
            raise
        owner = gh.repo.split("/", 1)[0]
        for pr in gh.list_pulls("open", head=f"{owner}:{branch}"):
            if (pr.get("head") or {}).get("ref") == branch:
                return pr
        raise

def run_pending(db, gh: GitHubClient, limit: int = 5) -> list:
    """Open PRs for up to `limit` eligible rows; a row is tried at most once per call."""
    done, seen = [], []
    for _ in range(limit):
        row = db.one(f"""UPDATE submissions SET archive_state='opening', archive_attempts=archive_attempts+1, archive_at=now()
                         WHERE id = (SELECT id FROM submissions
                                     WHERE (archive_state IN ('pending','failed') OR (archive_state='opening' AND archive_at < now() - interval '{STALE_OPENING}'))
                                       AND archive_attempts < %s AND NOT (id = ANY(%s::uuid[]))
                                     ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
                         RETURNING id""", (MAX_ATTEMPTS, seen))
        if not row:
            break
        sid = str(row["id"])
        seen.append(sid)
        try:
            url = open_archive_pr(db, gh, sid)
            db.exec("UPDATE submissions SET archive_state='opened', archive_pr=%s, archive_error=NULL, archive_at=now() WHERE id=%s", (url, sid))
            done.append((sid, url))
        except Exception as e:  # any failure is recorded on the row and retried later
            log.warning("archive PR for submission %s failed (%s)", sid, type(e).__name__)
            db.exec("UPDATE submissions SET archive_state='failed', archive_error=%s, archive_at=now() WHERE id=%s", (str(e)[:2000], sid))
            done.append((sid, f"failed: {e}"))
    return done

def schedule(background, app) -> bool:
    """Queue run_pending after the current response. `background` is FastAPI's BackgroundTasks (duck-typed)."""
    gh_app = getattr(app.state, "github", None)
    if gh_app is None:
        return False
    background.add_task(_run_safely, app.state.db, gh_app)
    return True

def _run_safely(db, gh_app):
    """The background task body: never raises (an exception here would only reach the server log as a traceback).
    Only the exception type is logged, never its text, which could in principle quote a credential."""
    try:
        return run_pending(db, gh_app.client())
    except Exception as e:
        log.warning("archive background run failed (%s)", type(e).__name__)
        return []
