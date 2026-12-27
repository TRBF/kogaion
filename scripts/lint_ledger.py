#!/usr/bin/env python3
"""Lint ledger.jsonl and the problems/ folders it refers to. Exit 1 on any ERROR; WARN lines never fail.

The honesty rules (ORCHESTRATOR §0), mechanised. A status is never higher than the files and
ledger fields that support it. Rules, in the order they run:

Every line
- JSON with a kebab-case slug and a status from ledger.ORDER (or a transient status);
  a meta record (slug starting with `_`) may only carry status POLICY (§10).

Every merged record (status = latest status line)
- status >= OPEN (incl. PARKED) needs problems/<slug>/statement.md
- a status copied from the shared ledger (lit_verdict_source: shared:lab-xxxxxx) is ALREADY_SOLVED or KNOWN_RESULT
  and carries lit_citation (§3)
- OPEN / IN_PROGRESS need the §4 scoring fields N, T, target; lean_route in witness|argument|none
- PARTIAL / SOLVED_* need a verification*.md report THAT CONTAINS A VERDICT ('## Verdict' / 'VERDICT:' /
  CORRECT|WRONG; §6.5), writeup.tex, result_summary, verification_level, novelty (alias novelty_class;
  §6.2); novelty independent_reproof needs a result_summary beginning "Independent reproof"
- SOLVED_FORMAL needs ledger field lean: yes AND a lean/ directory (problems/<slug>/lean/ or
  submissions/*/lean/) (§6.4(i)); DRAT / certificates alone are PARTIAL
- the per-status field set ledger.REQUIRED (§6 "Status labels and required fields"): next_step, round,
  claimed_result, claim_type, claim_files, lean (yes|partial|none|pending; none needs lean_reason and
  lean/INFEASIBLE.md), novelty vocabulary, stall_reason vocabulary, revisit_if, best_partial, ...
  A status run that began before STRICT_SINCE (2026-12-05) WARNs instead of failing; archive-bot lines
  (`submitted_by`) are exempt from these process fields and checked by check_archive_pr.py.
- STALLED from 2026-12-04 needs problems/<slug>/lemmas.md and a stall_reason (§9a);
  STALLED without critique_file is a WARN (§5.3)
- IN_PROGRESS / UNVERIFIED / PARTIAL / SOLVED_* first set on/after 2026-12-05 need formal_route (§3b)
- results with a claim packet (claim_sha256, claim.md, or first result line on/after 2026-12-05):
  claim_sha256 matches problems/<slug>/claim.md; `verifiers` lists YAML-headed reports whose
  claim_sha256 matches (else void); the required verifier set per claim_type (COMPUTATION: FIDELITY +
  RECOMPUTE; theorem-like: FIDELITY + 2 STEPS, + RECOMPUTE when claim.md lists certificates);
  a CORRECT RECOMPUTE names on-disk independent code under the problem dir; a CORRECT STEPS report
  quotes fetched citations; no confidence percentages; a "Most suspicious step that survived"
  section; SOLVED_FORMAL has a FIDELITY report with lean_statement: FAITHFUL (§6.0-6.3)

Repo level
- RESUME.md is generated (first line "# RESUME — generated"), never hand-written (§1.4); checked only
  when ledger.py has the generator (`resume`).
"""
import datetime, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ledger  # noqa: E402

SLUG = re.compile(r"_?[a-z0-9]+(-[a-z0-9]+)*")  # leading underscore = meta record (e.g. _policy, _operator)
TRANSIENT = {"LITCHECK", "POLICY"}  # statuses that appear mid-pipeline or on meta records
RESULT = {"SOLVED_FORMAL", "SOLVED_INFORMAL", "PARTIAL"}
NEEDS_STATEMENT = RESULT | {"UNVERIFIED", "IN_PROGRESS", "OPEN", "PARKED", "STALLED", "REJECTED", "KNOWN_RESULT"}
SCORING = ("N", "T", "target")                      # §4: set at lit-check, required to hold OPEN
LEAN_ROUTES = {"witness", "argument", "none"}        # §4 lean_route (lit-checker LEAN ROUTE line)

# Dates from which a rule is an ERROR; older status lines WARN (nothing is back-dated or invented).
STRICT_SINCE = "2026-12-05"          # required fields per status (§6)
POLICY_T = "2026-12-05"              # claim packets and role verifiers (§6.0-6.3)
STALL_PROTOCOL_SINCE = "2026-12-04"  # stall exit protocol (§9a); earlier STALLED records are grandfathered
FORMAL_ROUTE_SINCE = "2026-12-05"    # formal statement before solving (§3b)
FORMAL_ROUTE_STATUSES = {"IN_PROGRESS", "UNVERIFIED"} | RESULT

# ledger.py is the single source of truth for these when it defines them (ledger.py fields).
def _vocab(name, default):
    return getattr(ledger, name, default)

REQUIRED = _vocab("REQUIRED", {
    "OPEN":            ["N", "T", "lit_verdict", "next_step"],
    "IN_PROGRESS":     ["round", "next_step"],
    "UNVERIFIED":      ["claimed_result", "claim_type", "claim_files", "next_step"],
    "PARTIAL":         ["result_summary", "verification_level", "novelty", "lean"],
    "SOLVED_INFORMAL": ["result_summary", "verification_level", "novelty", "lean"],
    "SOLVED_FORMAL":   ["result_summary", "verification_level", "novelty", "lean"],
    "STALLED":         ["stall_reason", "revisit_if", "best_partial"],
    "REJECTED":        ["verification_report", "claimed_result"],
})
STALL_REASONS = _vocab("STALL_REASONS", {"SHARED_OBSTRUCTION", "CRITIC_NO_DIRECTION", "NO_DIRECTION", "BUDGET",
                                         "COMPUTE_LIMIT", "RANGE_REACHED", "VERIFIER_FATAL"})
LEAN_VALUES = _vocab("LEAN_VALUES", {"yes", "partial", "none", "pending"})
NOVELTY_VALUES = _vocab("NOVELTY_VALUES", {"new", "independent_reproof", "known"})
# claim_type: the upsert vocabulary (FULL_PROOF|DISPROOF|PARTIAL_PROOF|COMPUTATION) and the claim-packet
# vocabulary (COMPUTATION|THEOREM) are both accepted; everything but COMPUTATION takes the THEOREM verifier set.
CLAIM_TYPES = set(_vocab("CLAIM_TYPES", {"FULL_PROOF", "DISPROOF", "PARTIAL_PROOF", "COMPUTATION"})) | {"THEOREM"}
VERIFIER_SET = {"COMPUTATION": {"FIDELITY": 1, "RECOMPUTE": 1}, "THEOREM": {"FIDELITY": 1, "STEPS": 2}}
# fields with a dedicated rule below; the generic REQUIRED loop skips them so each problem is reported once
COVERED = {"result_summary", "verification_level", "novelty", "novelty_class", "lean", "N", "T", "target",
           "stall_reason", "claim_type"}

# A verification report counts only if it carries a verdict (§6.5): the verifier template's '## Verdict'
# header, the lit-checker's 'VERDICT:' line, or a summary stating CORRECT/WRONG (archive-merged records).
VERDICT_RE = re.compile(r"(?im)^##\s*verdict|\bverdict:|\b(CORRECT|WRONG)\b")
CONFIDENCE_RES = (re.compile(r"(?im)^\s*#*\s*confidence\b"), re.compile(r"(?i)\bconfidence\b[^\n]{0,60}\d{1,3}\s*%"))
MOST_SUSPICIOUS = re.compile(r"(?im)^##\s*Most suspicious step that survived")
FETCHED_HEADING = re.compile(r"(?im)^##\s[^\n]*\bFetched\b")


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def _verdict_reports(slug, root):
    d = os.path.join(root, "problems", slug)
    if not os.path.isdir(d):
        return []
    out = []
    for n in sorted(os.listdir(d)):
        if n.startswith("verification") and n.endswith(".md"):
            txt = _read(os.path.join(d, n))
            if txt is not None and VERDICT_RE.search(txt):
                out.append(n)
    return out


SUBMISSIONS_DIR = "submissions"   # archive bot layout: problems/<slug>/submissions/<id6>/ (functions/api/archive.ts)


def archive_gate_record(slug, submission_id, root):
    """Path of the archive bot's gate record for an archive-bot ledger line, or None when it is missing. <id6> is the
    first 6 hex characters of submission_id without dashes, the same rule check_archive_pr.py enforces on the PR."""
    sid = str(submission_id or "").replace("-", "")[:6]
    if len(sid) != 6:
        return None
    path = os.path.join(root, "problems", slug, SUBMISSIONS_DIR, sid, "verification-shared.md")
    return path if os.path.isfile(path) else None


def verdict_reports(slug, root):
    fn = getattr(ledger, "verdict_reports", None)
    return fn(slug, root) if fn else _verdict_reports(slug, root)


def header(path):
    """YAML front matter of a verifier report as a dict, or None if the file is missing or has no header."""
    txt = _read(path)
    if txt is None or not txt.startswith("---\n"):
        return None
    out = {}
    for line in txt.split("\n")[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = re.sub(r"\s+#.*$", "", v.strip())
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        out[k.strip()] = v
    return out


def section(text, heading_re):
    """Body text under the first `## ` heading matching heading_re, up to the next `## ` heading."""
    m = heading_re.search(text)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"(?m)^##\s", rest)
    return rest[:nxt.start()] if nxt else rest


def first_t(events, slug, statuses):
    ts = [e.get("t") or "" for e in events if e.get("slug") == slug and e.get("status") in statuses]
    return min(ts) if ts else ""


def hours_since(t_iso, now):
    try:
        return (now - datetime.datetime.fromisoformat(t_iso)).total_seconds() / 3600
    except (TypeError, ValueError):
        return None


def check_claim_packet(slug, r, st, pdir, errors):
    """§6.0-6.3: claim packet, role verifiers, required verifier set. Only for gated result records."""
    ct = r.get("claim_type")
    verifiers = r.get("verifiers")
    for k in ("claim_sha256", "claim_type", "verifiers"):
        if not r.get(k):
            errors.append(f"{slug}: status {st} but ledger record has no {k} (§6.0-6.3)")
    if ct and ct not in CLAIM_TYPES:
        errors.append(f"{slug}: claim_type={ct!r} not in {'|'.join(sorted(CLAIM_TYPES))}")
    claim = os.path.join(pdir, "claim.md")
    claim_txt = _read(claim)
    if claim_txt is None:
        errors.append(f"{slug}: status {st} but no problems/{slug}/claim.md (scripts/claim_packet.py)")
        actual = None
    else:
        actual = hashlib.sha256(claim_txt.encode("utf-8")).hexdigest()
        if r.get("claim_sha256") and r["claim_sha256"] != actual:
            errors.append(f"{slug}: claim_sha256 in the ledger differs from sha256(problems/{slug}/claim.md)")
    if verifiers is not None and not (isinstance(verifiers, list) and all(isinstance(v, str) for v in verifiers)):
        errors.append(f"{slug}: verifiers must be a list of report filenames")
        verifiers = []
    roles, headers = {}, []
    for name in verifiers or []:
        path = os.path.join(pdir, name)
        h = header(path)
        if h is None:
            errors.append(f"{slug}: verifier report {name} missing or no YAML header"); continue
        headers.append(h)
        if actual and h.get("claim_sha256") != actual:
            errors.append(f"{slug}: {name} is a void report (claim changed since it was written)")
        role = h.get("role", "")
        roles[role] = roles.get(role, 0) + 1
        body = _read(path) or ""
        if h.get("verdict") == "CORRECT":
            if role == "RECOMPUTE":
                code = h.get("independent_code") or []
                if not code:
                    errors.append(f"{slug}: {name} says CORRECT with an empty independent_code list")
                for p in code if isinstance(code, list) else [code]:
                    if p.startswith("/") or not os.path.exists(os.path.join(pdir, p)):
                        errors.append(f"{slug}: {name} independent_code {p} is not under problems/{slug}/ on disk")
            if role == "STEPS" and not (section(body, FETCHED_HEADING) or "").strip():
                errors.append(f"{slug}: {name} says CORRECT but quotes nothing under '## Fetched'")
            if any(rx.search(body) for rx in CONFIDENCE_RES):
                errors.append(f"{slug}: {name} contains a confidence percentage; the 'Most suspicious step' section replaces it")
            if not MOST_SUSPICIOUS.search(body):
                errors.append(f"{slug}: {name} has no '## Most suspicious step that survived' section")
    if ct in CLAIM_TYPES and verifiers:
        key = "COMPUTATION" if ct == "COMPUTATION" else "THEOREM"
        need = dict(VERIFIER_SET[key])
        certs = section(claim_txt or "", re.compile(r"(?im)^##\s*Certificates\b")) or ""
        if key == "THEOREM" and any(l.startswith("- ") for l in certs.splitlines()):
            need["RECOMPUTE"] = 1
        for role, n in need.items():
            if roles.get(role, 0) < n:
                errors.append(f"{slug}: claim_type {ct} needs {n} {role} report(s) in verifiers, found {roles.get(role, 0)}")
    if st == "SOLVED_FORMAL" and not any(h.get("role") == "FIDELITY" and h.get("lean_statement") == "FAITHFUL" for h in headers):
        errors.append(f"{slug}: SOLVED_FORMAL needs a FIDELITY report with lean_statement: FAITHFUL written after the formalizer (§6.1, §6.4)")


def main(root=ROOT):
    errors, warnings = [], []
    now = datetime.datetime.now(datetime.timezone.utc)
    path = os.path.join(root, "ledger.jsonl")
    for n, line in enumerate(open(path), 1):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"line {n}: not JSON ({e})"); continue
        slug = r.get("slug")
        if not isinstance(slug, str) or not SLUG.fullmatch(slug):
            errors.append(f"line {n}: bad slug {slug!r}")
        if "status" in r and r["status"] not in ledger.ORDER and r["status"] not in TRANSIENT:
            errors.append(f"line {n}: unknown status {r['status']!r}")
        if isinstance(slug, str) and slug.startswith("_") and "status" in r and r["status"] != "POLICY":
            errors.append(f"line {n}: meta record {slug} may only carry status POLICY, not {r['status']!r}")
    ledger.ROOT = root
    ledger.LEDGER = path
    events = ledger.load_events(path)
    # per slug: last status line (archive flag), t of the last `lean` write, t the current status run began
    last_status_line, lean_set_t, entered_t = {}, {}, {}
    for e in events:
        if "status" in e:
            last_status_line[e.get("slug")] = e
            if entered_t.get(e.get("slug"), ("", ""))[0] != e["status"]:
                entered_t[e.get("slug")] = (e["status"], e.get("t") or "")
        if "lean" in e:
            lean_set_t[e.get("slug")] = e.get("t")

    for slug, r in ledger.load().items():
        st = r.get("status")
        pdir = os.path.join(root, "problems", slug)
        has = lambda f: os.path.exists(os.path.join(pdir, f))
        line = last_status_line.get(slug) or {}
        archive = "submitted_by" in line                       # archive-bot line: checked by check_archive_pr.py
        # a status run that began before STRICT_SINCE is grandfathered (WARN); re-asserting it does not re-gate it
        sev = errors if entered_t.get(slug, ("", ""))[1] >= STRICT_SINCE else warnings
        nc = r.get("novelty_class") or r.get("novelty")

        if st in NEEDS_STATEMENT and not has("statement.md"):
            errors.append(f"{slug}: status {st} but no problems/{slug}/statement.md")

        # §4 scoring at lit-check
        if st in ("OPEN", "IN_PROGRESS"):
            missing = [k for k in SCORING if r.get(k) in (None, "")]
            if missing:
                errors.append(f"{slug}: status {st} without scoring fields {missing} (ORCHESTRATOR §4)")
        if r.get("lean_route") not in (None, "") and r.get("lean_route") not in LEAN_ROUTES:
            errors.append(f"{slug}: lean_route={r.get('lean_route')!r} not in witness|argument|none")

        # a status taken from the shared ledger instead of a local lit-check (§3): who said so, and what it rests on
        src = r.get("lit_verdict_source")
        if src not in (None, "") and (line.get("lit_verdict_source") == src or st in ("ALREADY_SOLVED", "KNOWN_RESULT")):
            if not re.fullmatch(r"shared:lab-[0-9a-f]{6}", str(src)):
                errors.append(f"{slug}: lit_verdict_source={src!r} is not shared:lab-xxxxxx")
            if st not in ("ALREADY_SOLVED", "KNOWN_RESULT"):
                errors.append(f"{slug}: status {st} rests on lit_verdict_source, which supports only ALREADY_SOLVED and KNOWN_RESULT (§3)")
            if not r.get("lit_citation"):
                errors.append(f"{slug}: lit_verdict_source without lit_citation (§3)")

        # results: evidence files and fields
        if st in RESULT:
            if archive:
                # the bot's top-level verification-shared.md is a pointer; the gate record (build / fidelity / novelty
                # verdicts) lives under submissions/<id6>/, named by the line's submission_id (check_archive_pr.py)
                rec = archive_gate_record(slug, r.get("submission_id"), root)
                if not rec:
                    errors.append(f"{slug}: status {st} (archive line) but no problems/{slug}/{SUBMISSIONS_DIR}/<id6>/"
                                  f"verification-shared.md for submission_id {r.get('submission_id')!r}")
            elif not verdict_reports(slug, root):
                errors.append(f"{slug}: status {st} but no problems/{slug}/verification*.md containing a verdict "
                              f"('## Verdict' / 'VERDICT:' / CORRECT|WRONG)")
            if not has("writeup.tex"):
                errors.append(f"{slug}: status {st} but no problems/{slug}/writeup.tex")
            for k in ("result_summary", "verification_level"):
                if not r.get(k):
                    errors.append(f"{slug}: status {st} but ledger record has no {k}")
            if not archive:
                if not nc:
                    sev.append(f"{slug}: status {st} but ledger record has no novelty_class/novelty (§6.2)")
                elif nc not in NOVELTY_VALUES:
                    sev.append(f"{slug}: novelty={nc!r} not in {'|'.join(sorted(NOVELTY_VALUES))}")
                if nc == "independent_reproof" and not str(r.get("result_summary", "")).startswith("Independent reproof"):
                    errors.append(f"{slug}: novelty_class independent_reproof but result_summary does not begin with 'Independent reproof'")
                lean = r.get("lean")
                if lean not in LEAN_VALUES:
                    sev.append(f"{slug}: missing lean field; dispatch formalizer or write lean/INFEASIBLE.md (§6.4)")
                elif lean == "none" and (not r.get("lean_reason") or not has(os.path.join("lean", "INFEASIBLE.md"))):
                    sev.append(f"{slug}: lean: none needs lean_reason and problems/{slug}/lean/INFEASIBLE.md (§6.4(ii))")
                elif lean == "pending":
                    h = hours_since(lean_set_t.get(slug), now)
                    if h is None or h > 7 * 24:
                        warnings.append(f"{slug}: lean: pending for more than 7 days; dispatch formalizer or write lean/INFEASIBLE.md (§6.4)")
        if st == "SOLVED_FORMAL":
            lean_dirs = [os.path.join(pdir, "lean")] + glob.glob(os.path.join(pdir, "submissions", "*", "lean"))
            if r.get("lean") != "yes" or not any(os.path.isdir(d) for d in lean_dirs):
                errors.append(f"{slug}: SOLVED_FORMAL needs ledger field lean: yes and a lean/ directory "
                              f"(problems/{slug}/lean/ or submissions/*/lean/) (§6.4(i)); DRAT/certificates alone are PARTIAL")

        # required fields per status (§6 "Status labels and required fields")
        if not archive:
            for k in REQUIRED.get(st, []):
                if k not in COVERED and not r.get(k):
                    sev.append(f"{slug}: status {st} but no {k}")
            if st == "UNVERIFIED" and r.get("claim_type") not in CLAIM_TYPES:
                sev.append(f"{slug}: status UNVERIFIED but claim_type not in {'|'.join(sorted(CLAIM_TYPES))}")

        # stalls (§9a, §5.3)
        if st == "STALLED":
            protocol = str(r.get("t", "")) >= STALL_PROTOCOL_SINCE
            if protocol and not has("lemmas.md"):
                errors.append(f"{slug}: status STALLED but no problems/{slug}/lemmas.md (ORCHESTRATOR 9a)")
            if not r.get("stall_reason"):
                (errors if protocol else sev).append(f"{slug}: status STALLED but ledger record has no stall_reason (ORCHESTRATOR 9a)")
            elif not archive and r["stall_reason"] not in STALL_REASONS:
                sev.append(f"{slug}: stall_reason={r['stall_reason']!r} not in {'|'.join(sorted(STALL_REASONS))}")
            bp = r.get("best_partial")
            if not archive and bp and str(bp).strip().lower() != "none" and not has("lemmas.md"):
                sev.append(f"{slug}: best_partial set but no problems/{slug}/lemmas.md to record it (§9a)")
            if not r.get("critique_file"):
                warnings.append(f"{slug}: STALLED without critique_file")

        # formal route before solving (§3b)
        if st in FORMAL_ROUTE_STATUSES and not archive and not r.get("formal_route"):
            if first_t(events, slug, FORMAL_ROUTE_STATUSES) >= FORMAL_ROUTE_SINCE:
                errors.append(f"{slug}: status {st} after {FORMAL_ROUTE_SINCE} but no formal_route (ORCHESTRATOR §3b)")

        # claim packet and role verifiers (§6.0-6.3), gated so historical records stay clean
        if st in RESULT and not archive:
            gated = bool(r.get("claim_sha256")) or has("claim.md") or first_t(events, slug, RESULT) >= POLICY_T
            if gated:
                check_claim_packet(slug, r, st, pdir, errors)

    # repo-level: RESUME.md is generated by ledger.py, never hand-written (§1.4)
    resume = os.path.join(root, "RESUME.md")
    if hasattr(ledger, "resume") and os.path.exists(resume):
        first = (_read(resume) or "").split("\n", 1)[0]
        if not first.startswith("# RESUME — generated"):
            errors.append("RESUME.md is hand-written; run scripts/ledger.py status")

    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    print(f"ledger lint: {len(errors)} error(s), {len(warnings)} warning(s) (status runs begun before {STRICT_SINCE} warn "
          f"instead of fail; archive-bot lines are checked by check_archive_pr.py)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ROOT))
