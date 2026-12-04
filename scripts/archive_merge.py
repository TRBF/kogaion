#!/usr/bin/env python3
"""Scheduled auto-merge of archive-bot pull requests (.github/workflows/archive-merge.yml).
A PR merges when: label `bot`, no `veto`, no `informal`, not a draft, older than ARCHIVE_VETO_HOURS, head branch
starts with `bot/`, base branch is `main`, authored by a Bot user whose login matches ARCHIVE_BOT_LOGIN
(env var, default "kogaion-archive-bot[bot]"), GitHub does not report mergeable_state "blocked", the newest check run
of every job on its head commit completed without failing, and each of REQUIRED_CHECKS (the archive shape job in
check.yml) ran and concluded "success" (a skipped or missing shape check is not green).
The merge itself is done with git in the workflow's checkout, not through the GitHub merge API: every archive PR
appends one line to ledger.jsonl, so two open PRs conflict on GitHub as soon as one of them merges. git_merge() merges
the PR head into a fresh origin/main with `ledger.jsonl merge=union` (also in .gitattributes), checks that every
ledger line parses and that the line count is main's plus the PR's new lines, and pushes main (a non-fast-forward push
just fails and the next run retries). Any other conflict is left for a maintainer. GitHub marks the PR merged because
its head commit becomes an ancestor of main. Standard library only."""
import argparse, json, os, subprocess, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from github_client import GitHubClient  # noqa: E402

ARCHIVE_VETO_HOURS = 1   # owner decision 2026-12-01 (spec default was 24); change it here only
ARCHIVE_BOT_LOGIN = os.environ.get("ARCHIVE_BOT_LOGIN", "kogaion-archive-bot[bot]")
LABEL_BOT, LABEL_VETO, LABEL_INFORMAL = "bot", "veto", "informal"
GREEN = ("success", "skipped", "neutral")
# check runs that must exist on the head commit and conclude "success" (not skipped): the job id of
# scripts/check_archive_pr.py in .github/workflows/check.yml, which is also its check-run name
REQUIRED_CHECKS = ("archive-pr",)

def _labels(pr):
    return {l["name"] for l in pr.get("labels", [])}

def eligible(pr, now):
    labels = _labels(pr)
    if LABEL_BOT not in labels:
        return False, "not a bot PR"
    if LABEL_INFORMAL in labels:
        return False, "informal: never auto-merged"
    if LABEL_VETO in labels:
        return False, "vetoed"
    if pr.get("draft"):
        return False, "draft"
    created = datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
    age = now - created
    if age < timedelta(hours=ARCHIVE_VETO_HOURS):
        return False, f"veto window open ({age.total_seconds() / 3600:.1f}h < {ARCHIVE_VETO_HOURS}h)"
    if not pr["head"]["ref"].startswith("bot/"):
        return False, "head ref is not a bot/ branch"
    if pr["base"]["ref"] != "main":
        return False, "base ref is not main"
    user = pr.get("user", {})
    if user.get("type") != "Bot":
        return False, "author is not a Bot"
    if user.get("login") != ARCHIVE_BOT_LOGIN:
        return False, f"author is not {ARCHIVE_BOT_LOGIN}"
    return True, "eligible"

def latest_runs(runs):
    """One run per check name: the one with the newest started_at (a re-run supersedes the failed run it replaces;
    a closed-and-reopened PR gets a second workflow run for the same commit)."""
    best = {}
    for r in runs:
        if r["name"] not in best or (r.get("started_at") or "") > (best[r["name"]].get("started_at") or ""):
            best[r["name"]] = r
    return list(best.values())

def checks_green(gh, sha):
    runs = latest_runs(gh.check_runs(sha).get("check_runs", []))
    if not runs:
        return False, "not green: no check runs"
    bad = [r["name"] for r in runs if r.get("status") != "completed" or r.get("conclusion") not in GREEN]
    if bad:
        return False, f"not green: {bad}"
    missing = [n for n in REQUIRED_CHECKS
               if not any(r["name"] == n and r.get("status") == "completed" and r.get("conclusion") == "success" for r in runs)]
    if missing:
        return False, f"not green: required check(s) did not succeed: {missing}"
    return True, "green"

GIT_IDENTITY = ("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com")

def _git(repo, *args, check=False):
    p = subprocess.run(["git", "-C", repo, *GIT_IDENTITY, *args], capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(f"git {args[0]} failed: {(p.stderr or p.stdout).strip().splitlines()[:1]}")
    return p

def _ledger_lines(repo, rev):
    p = _git(repo, "show", f"{rev}:ledger.jsonl")
    return p.stdout.splitlines() if p.returncode == 0 else []

def git_merge(repo, number, head_ref, head_sha, title, remote="origin"):
    """Merge PR #number (head_ref at head_sha, as reported by the API) into main and push. Returns (ok, message).
    Leaves the checkout on a clean main whatever happens."""
    try:
        _git(repo, "fetch", "--quiet", remote, f"+refs/heads/main:refs/remotes/{remote}/main",
             f"+refs/heads/{head_ref}:refs/remotes/{remote}/{head_ref}", check=True)
        if _git(repo, "rev-parse", f"refs/remotes/{remote}/{head_ref}", check=True).stdout.strip() != head_sha:
            return False, f"head of {head_ref} is no longer {head_sha[:7]}"
        attrs = _git(repo, "rev-parse", "--git-path", "info/attributes", check=True).stdout.strip()
        attrs = attrs if os.path.isabs(attrs) else os.path.join(repo, attrs)
        os.makedirs(os.path.dirname(attrs), exist_ok=True)
        if "ledger.jsonl merge=union" not in (open(attrs).read() if os.path.exists(attrs) else ""):
            with open(attrs, "a") as f:
                f.write("ledger.jsonl merge=union\n")
        _git(repo, "checkout", "--quiet", "-B", "main", f"{remote}/main", check=True)
        base = _git(repo, "merge-base", f"{remote}/main", head_sha, check=True).stdout.strip()
        msg = f"{title} (#{number})\n\nMerged by archive-merge after the {ARCHIVE_VETO_HOURS} h veto window; CI green on {head_sha[:7]}."
        m = _git(repo, "merge", "--no-ff", "--no-edit", "-m", msg, head_sha)
        if m.returncode:
            conflicts = _git(repo, "diff", "--name-only", "--diff-filter=U").stdout.split()
            _git(repo, "merge", "--abort")
            return False, f"merge conflict outside ledger.jsonl: {conflicts or (m.stderr or m.stdout).strip().splitlines()[:1]}"
        expected = len(_ledger_lines(repo, f"{remote}/main")) + len(_ledger_lines(repo, head_sha)) - len(_ledger_lines(repo, base))
        merged = _ledger_lines(repo, "HEAD")
        bad = [i + 1 for i, l in enumerate(merged) if not _json_ok(l)]
        if bad or len(merged) != expected:
            _git(repo, "reset", "--quiet", "--hard", f"{remote}/main")
            return False, f"merged ledger.jsonl rejected: {len(merged)} lines (expected {expected}), unparsable lines {bad}"
        if _git(repo, "push", "--quiet", remote, "HEAD:refs/heads/main").returncode:
            _git(repo, "reset", "--quiet", "--hard", f"{remote}/main")
            return False, "push to main rejected (main moved); retried next run"
        return True, _git(repo, "rev-parse", "HEAD").stdout.strip()
    except RuntimeError as e:
        _git(repo, "merge", "--abort")
        return False, str(e)

def _json_ok(line):
    try:
        return isinstance(json.loads(line), dict)
    except ValueError:
        return False

def run(gh, now=None, dry=False, merger=None):
    """merger(number, head_ref, head_sha, title) -> (ok, message); defaults to git_merge in this checkout."""
    now = now or datetime.now(timezone.utc)
    merger = merger or (lambda n, ref, sha, title: git_merge(ROOT, n, ref, sha, title))
    out = []
    for pr in gh.list_pulls("open"):
        ok, why = eligible(pr, now)
        if not ok:
            out.append(f"#{pr['number']} skip: {why}"); continue
        full = gh.get_pull(pr["number"])
        if full.get("mergeable_state") == "blocked":
            out.append(f"#{pr['number']} skip: mergeable_state blocked"); continue
        green, why = checks_green(gh, full["head"]["sha"])
        if not green:
            out.append(f"#{pr['number']} skip: {why}"); continue
        if dry:
            out.append(f"#{pr['number']} would merge"); continue
        ok, msg = merger(pr["number"], full["head"]["ref"], full["head"]["sha"], full.get("title") or f"archive PR #{pr['number']}")
        out.append(f"#{pr['number']} merged {msg[:7]}" if ok else f"#{pr['number']} merge failed: {msg}")
    return out

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    a = ap.parse_args(argv)
    token = os.environ.get("GITHUB_TOKEN")
    if not (token and a.repo):
        print("archive_merge: GITHUB_TOKEN and GITHUB_REPOSITORY (or --repo) are required"); return 2
    for line in run(GitHubClient(a.repo, token), dry=a.dry_run):
        print(line)
    return 0

if __name__ == "__main__":
    sys.exit(main())
