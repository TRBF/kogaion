#!/usr/bin/env python3
"""Record GitHub clone and view counts into site/data/installs.json.

GitHub keeps traffic for 14 days; this script is run daily by
.github/workflows/traffic.yml so the history survives. Every install path
(installer, INSTALL.md, plugin marketplace) clones the repo, so unique cloners
are the closest thing to an install count without sending anything from users'
machines.

Env: GITHUB_TOKEN (needs push/admin read on the repo), GITHUB_REPOSITORY (owner/name).
"""
import datetime, json, os, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "data", "installs.json")


def api(repo, kind, token):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/traffic/{kind}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # 202 = GitHub is still computing the stats, 429 = rate limited, 5xx = GitHub trouble: all transient, and a
        # failed run emails the maintainer, so leave the file alone and let the next hourly run try again.
        if e.code == 202 or e.code == 429 or e.code >= 500:
            print(f"::notice::traffic API returned HTTP {e.code} for {kind}; retrying next run")
            sys.exit(0)
        raise


def main():
    repo = os.environ.get("GITHUB_REPOSITORY", "TRBF/kogaion")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN not set")
    clones, views = api(repo, "clones", token), api(repo, "views", token)

    data = {"days": {}, "windows": []}
    if os.path.exists(OUT):
        data = json.load(open(OUT))
        data.setdefault("days", {}); data.setdefault("windows", [])
    # daily rows, keyed by date; later runs overwrite the same day with GitHub's final numbers
    for row in clones.get("clones", []):
        d = row["timestamp"][:10]
        data["days"].setdefault(d, {})
        data["days"][d].update({"clones": row["count"], "unique_clones": row["uniques"]})
    for row in views.get("views", []):
        d = row["timestamp"][:10]
        data["days"].setdefault(d, {})
        data["days"][d].update({"views": row["count"], "unique_views": row["uniques"]})
    today = datetime.date.today().isoformat()
    # 14-day window as GitHub dedupes it (unique over the whole window, not a sum of days)
    win = {"date": today, "clones": clones.get("count", 0), "unique_clones": clones.get("uniques", 0),
           "views": views.get("count", 0), "unique_views": views.get("uniques", 0)}
    data["windows"] = [w for w in data["windows"] if w["date"] != today] + [win]
    days = sorted(data["days"].items())
    data["since"] = days[0][0] if days else today
    data["totals"] = {"clones": sum(v.get("clones", 0) for _, v in days),
                      "views": sum(v.get("views", 0) for _, v in days)}
    data["latest"] = win
    data["updated"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True); f.write("\n")
    print(f"{repo}: last 14 days {win['unique_clones']} unique cloners / {win['clones']} clones, "
          f"{win['unique_views']} unique visitors; totals since {data['since']}: {data['totals']}")


if __name__ == "__main__":
    main()
