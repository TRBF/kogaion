"""Archive bot: turns an accepted lean submission (or a twice-reviewed informal one) into a pull request.
Runs inside the API as a background task started by the review that completes the third gate; failed rows are
retried from the next review call or /health probe. Imports nothing from FastAPI so scripts/ can reuse the constants.

Layout: everything a submission contributes -- its filtered payload (`lean/`, `writeup.tex`, ...), the two review
records (`review/fidelity.md`, `review/novelty.md`) and the gate record (`verification-shared.md`) -- goes under
`problems/<slug>/submissions/<id6>/`, always as additions, so a second accepted submission for the same slug never
touches the first one's files. At the top level the bot writes `problems/<slug>/statement.md`, `writeup.tex` (a copy
of the submission's) and `verification-shared.md` (a pointer into `submissions/`) ONLY when they are absent on
`main`, so `scripts/lint_ledger.py` passes for a new slug; `scripts/check_archive_pr.py` enforces exactly this shape.

Design note on conflicts: every archive PR appends one line to ledger.jsonl on top of whatever is on `main` at the
moment the PR's branch was built (`open_archive_pr` reads main once, via `base_sha`). Two archive PRs open at the same
time each append their own line on top of the *same* base content (and, for a slug new on main, both add the same
top-level files), so once one of them merges the other goes into merge conflict. Per-submission directories never
collide with each other (a directory already on main for this `<id6>` is refused outright). This module does not
resolve ledger conflicts: a re-run of `open_archive_pr` for the conflicting submission -- which force-updates the
branch via `_push_branch` and so rebuilds the tree from the now-current `main`, skipping top-level files main now
has -- is what is expected to rebuild a conflicting PR."""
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
# A row is due for an archive attempt when: it is freshly 'pending'; or it is 'opening' but stale (a crashed
# attempt); or it is 'failed' and its exponential backoff has elapsed (5, 10, 20, 40 minutes for attempts
# 1, 2, 3, 4 -- archive_attempts is incremented before the row can go 'failed', so attempts-1 starts at 0).
# One fragment, used by run_pending, /health's pre-check and archive_after_gate's retry probe, so a row that
# is not due is never the reason GitHub gets called -- not from a hammered /health, not from a retry loop.
ARCHIVE_DUE_SQL = ("(archive_state='pending' OR "
                   f"(archive_state='opening' AND archive_at < now() - interval '{STALE_OPENING}') OR "
                   "(archive_state='failed' AND archive_at < now() - (interval '5 minutes' * power(2, greatest(archive_attempts - 1, 0)))))")
# paths the bot writes itself; a payload file at one of these is dropped so a lab cannot forge a review or the statement
RESERVED_FILES = {"statement.md", "verification-shared.md"}
RESERVED_DIRS = ("review/", "submissions/")
SUBMISSIONS_DIR = "submissions"
# top-level problems/<slug>/ files an archive PR may add, and only when main lacks them (lint_ledger's minimum for a result)
TOP_LEVEL_FILES = ("statement.md", "writeup.tex", "verification-shared.md")
UNTRUSTED_MAX = 2000

class ArchiveError(Exception):
    pass

def lab_tag(lab_id) -> str:
    return f"lab-{str(lab_id).replace('-', '')[:6]}"

def id6(sid) -> str:
    return str(sid).replace("-", "")[:6]

def branch_name(slug: str, sid) -> str:
    return f"bot/{slug}-{id6(sid)}"

def submission_dir(slug: str, sid) -> str:
    return f"problems/{slug}/{SUBMISSIONS_DIR}/{id6(sid)}"

def filter_payload(payload: bytes, lab_slug: str) -> dict[str, bytes]:
    try:
        files = extract_strict(payload, lab_slug)
    except PayloadError as e:
        raise ArchiveError(f"payload: {e}")
    keep = {p: b for p, b in files.items() if any(p.endswith(ext) for ext in ARCHIVE_ALLOWLIST)
            and p.lower() not in RESERVED_FILES and not p.lower().startswith(RESERVED_DIRS)}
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
        level = (f"shared ledger: Lean kernel build {sub['build_verdict']} ({sub['toolchain']}; axioms {sub['axioms']}); "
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

def verification_pointer(slug, sid) -> str:
    return "\n".join(["# Verification via the shared ledger", "",
                      f"Each accepted shared-ledger submission for `{slug}` keeps its own gate record, reviews and files under",
                      f"`problems/{slug}/{SUBMISSIONS_DIR}/<id6>/`. The first one archived is",
                      f"[`{SUBMISSIONS_DIR}/{id6(sid)}/verification-shared.md`]({SUBMISSIONS_DIR}/{id6(sid)}/verification-shared.md);",
                      "the `submission_id` field of each ledger line names the rest.", ""])

def statement_md(problem) -> str:
    src = problem["source_citation"] + (f" ({problem['source_url']})" if problem.get("source_url") else "")
    quoted = "> " + problem["statement_verbatim"].replace("\n", "\n> ")
    return f"# {problem.get('title') or problem['canonical_slug']}\n\n**Source:** {src}\n\n**Statement (verbatim):**\n\n{quoted}\n\nWritten by the shared-ledger archive bot from the problem row.\n"

def pr_title(sub, problem) -> str:
    return f"archive: {problem['canonical_slug']} ({status_for(sub)}) from {lab_tag(sub['lab_id'])}"

def pr_marker(sid) -> str:
    """The exact first line every bot-authored PR body starts with. `_open_or_find_pull` uses this -- and only
    this, matched against the first line alone -- to decide whether an existing open PR belongs to `sid`. It
    must not fall back to searching the whole body, because the body also carries the submitting lab's
    untrusted `summary` (see `_untrusted` below): a lab could plant the text `submission <some-uuid>` inside its
    own summary, and a later, unrelated submission that collides on the truncated branch name would then be
    free to adopt that PR. The marker line is written only by this module, never by submitter-controlled text."""
    return f"<!-- kogaion-archive submission {sid} -->"

def pr_body(sub, problem, files: dict[str, bytes], line: dict) -> str:
    out = [pr_marker(sub["id"]), "",
           f"Automated archive PR for shared-ledger submission `{sub['id']}` ({sub['kind']}) by `{lab_tag(sub['lab_id'])}`.", "",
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
    sdir = submission_dir(slug, sub["id"])
    files = {f"{sdir}/{p}": b for p, b in payload_files.items()}
    for p, text in review_files(sub, problem).items():
        files[f"{sdir}/{p}"] = text.encode()
    base_sha = gh.branch_sha(BASE_BRANCH)
    base_tree = gh.commit_tree(base_sha)
    if gh.get_file(f"{sdir}/verification-shared.md", base_sha) is not None:
        raise ArchiveError("submission directory collision")   # another submission sharing these 6 hex characters
    top = {"statement.md": statement_md(problem).encode(), "writeup.tex": payload_files.get("writeup.tex"),
           "verification-shared.md": verification_pointer(slug, sub["id"]).encode()}
    for name in TOP_LEVEL_FILES:
        path = f"problems/{slug}/{name}"
        if top[name] is not None and gh.get_file(path, base_sha) is None:
            files[path] = top[name]
    ledger = gh.get_file("ledger.jsonl", base_sha) or b""
    if ledger and not ledger.endswith(b"\n"):
        ledger += b"\n"
    line = ledger_line(sub, problem)
    # ensure_ascii=True (the json default) so U+2028/U+0085 -- which some JSON Lines readers treat as a line
    # break -- are escaped to \uXXXX rather than appended raw; every ledger line stays exactly one physical line.
    files["ledger.jsonl"] = ledger + (json.dumps(line, ensure_ascii=True) + "\n").encode()
    entries = [{"path": p, "mode": "100644", "type": "blob", "sha": gh.create_blob(b)} for p, b in sorted(files.items())]
    tree = gh.create_tree(base_tree, entries)
    commit = gh.create_commit(f"{pr_title(sub, problem)}\n\nsubmission {sub['id']}\n", tree, base_sha)
    branch = branch_name(slug, sub["id"])
    _push_branch(gh, branch, commit, sub["id"])
    pr = _open_or_find_pull(gh, branch, pr_title(sub, problem), pr_body(sub, problem, files, line), sub["id"])
    gh.add_labels(pr["number"], [LABEL_BOT] + ([LABEL_INFORMAL] if sub["kind"] == "informal" else []))
    return pr["html_url"]

def _belongs_to_submission(sid, text) -> bool:
    """True when `text` (a commit message written by this module, via `create_commit`) marks itself as belonging
    to submission `sid`, allowing for the backtick the bot itself wraps ids in. `branch_name` truncates the id to
    6 hex characters, so two different submissions can share a branch name; this is what tells a legitimate retry
    apart from that collision. Only used by `_push_branch`: a commit message is never submitter-controlled text.
    `_open_or_find_pull` cannot use this -- a PR body embeds the submitter's untrusted `summary`, so it instead
    matches the bot-authored marker line (`pr_marker`) against the body's first line alone."""
    return bool(re.search(rf"submission\s*`?{re.escape(str(sid))}`?", text or ""))

def _push_branch(gh, branch, commit, sid):
    """A retry after a crash may find the branch already pushed: point it at the fresh commit. But the branch name
    is only the slug plus 6 hex characters of the id, so a different submission could legitimately already own it;
    force-updating that branch would silently discard someone else's commit. Refuse instead."""
    try:
        gh.create_branch(branch, commit)
    except GitHubError as e:
        if e.status != 422:
            raise
        existing_sha = gh.branch_sha(branch)
        existing_message = gh.call("GET", f"/repos/{gh.repo}/git/commits/{existing_sha}").get("message")
        if not _belongs_to_submission(sid, existing_message):
            raise ArchiveError("branch name collision")
        gh.update_ref(branch, commit, force=True)

def _open_or_find_pull(gh, branch, title, body, sid) -> dict:
    """A retry after a crash may find the PR already open for this branch: reuse it. Unlike `_push_branch`'s
    commit-message check, this must not search the whole PR body for `submission <sid>` -- the body embeds the
    submitting lab's untrusted `summary`, and a lab could plant that exact text in its own summary to make a
    later, branch-colliding submission adopt its PR. Instead, only the body's FIRST LINE is checked, and only
    for an exact match against the bot-authored marker (`pr_marker`), which submitter text can never produce."""
    try:
        return gh.create_pull(title, branch, BASE_BRANCH, body)
    except GitHubError as e:
        if e.status != 422:
            raise
        owner = gh.repo.split("/", 1)[0]
        marker = pr_marker(sid)
        for pr in gh.list_pulls("open", head=f"{owner}:{branch}"):
            if (pr.get("head") or {}).get("ref") == branch:
                first_line = (pr.get("body") or "").split("\n", 1)[0]
                if first_line != marker:
                    raise ArchiveError("branch name collision")
                return pr
        raise

def run_pending(db, gh: GitHubClient, limit: int = 5) -> list:
    """Open PRs for up to `limit` eligible rows; a row is tried at most once per call."""
    done, seen = [], []
    for _ in range(limit):
        row = db.one(f"""UPDATE submissions SET archive_state='opening', archive_attempts=archive_attempts+1, archive_at=now()
                         WHERE id = (SELECT id FROM submissions
                                     WHERE {ARCHIVE_DUE_SQL}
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
