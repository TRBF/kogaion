#!/usr/bin/env python3
"""Scheduled auto-merge of archive-bot pull requests (.github/workflows/archive-merge.yml).
A PR merges when: label `bot`, no `veto`, no `informal`, not a draft, older than ARCHIVE_VETO_HOURS, head branch
starts with `bot/`, base branch is `main`, authored by a Bot user whose login matches ARCHIVE_BOT_LOGIN
(env var, default "kogaion-archive-bot[bot]"), GitHub reports mergeable_state "clean", every check run on
its head commit completed without failing, and each of REQUIRED_CHECKS (the archive shape job in check.yml) ran and
concluded "success" (a skipped or missing shape check is not green). Standard library only."""
import argparse, os, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from api.github_client import GitHubClient, GitHubError  # noqa: E402

ARCHIVE_VETO_HOURS = 24   # spec: may be lowered to 1 after 10 consecutive un-vetoed merges; change it here only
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

def checks_green(gh, sha):
    runs = gh.check_runs(sha).get("check_runs", [])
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

def run(gh, now=None, dry=False):
    now = now or datetime.now(timezone.utc)
    out = []
    for pr in gh.list_pulls("open"):
        ok, why = eligible(pr, now)
        if not ok:
            out.append(f"#{pr['number']} skip: {why}"); continue
        full = gh.get_pull(pr["number"])
        if full.get("mergeable_state") != "clean":
            out.append(f"#{pr['number']} skip: mergeable_state {full.get('mergeable_state')}"); continue
        green, why = checks_green(gh, full["head"]["sha"])
        if not green:
            out.append(f"#{pr['number']} skip: {why}"); continue
        if dry:
            out.append(f"#{pr['number']} would merge"); continue
        try:
            gh.merge_pull(pr["number"], "squash", full["head"]["sha"])
            out.append(f"#{pr['number']} merged")
        except GitHubError as e:
            out.append(f"#{pr['number']} merge failed: {e}")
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
