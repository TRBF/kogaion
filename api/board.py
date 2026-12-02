"""The public board: the shared ledger in the shape the website reads (site/data/shared.json).

`build` mirrors scripts/shared_snapshot.py:build on purpose and tests/api/test_board.py checks that the two agree,
so GET /board and the committed snapshot are interchangeable for the site. Keep the two in step.
"""

def flags(acc):
    # the shared ledger v1 rejects native_decide outright, so there is no axiom flag (no ofReduceBool) to carry
    return ["independent_reproof"] if acc.get("novelty") == "independent_reproof" else []

def build(problems, submissions, fetched_at):
    """problems: problem_summary() rows (any role's view); submissions: _public_row() rows (the lab view)."""
    probs = []
    for p in problems:
        acc = p.get("accepted")
        probs.append({"id": p["id"], "slug": p.get("canonical_slug"), "title": p.get("title"), "source_key": p.get("source_key"),
                      "source_url": p.get("source_url"), "status": p["status"], "live_claims": p.get("live_claims", 0),
                      "claims": p.get("claims", []), "assessment": p.get("assessment"),
                      "accepted": None if not acc else {"lab": acc.get("lab"), "summary": acc.get("summary"), "novelty": acc.get("novelty"),
                                                        "fidelity": acc.get("fidelity"), "flags": flags(acc)}})
    # submitter prose (summary) is deliberately not copied: the site shows structured fields only for unreviewed rows
    subs = [{"id": s["id"], "problem_id": s["problem_id"], "lab": s["lab"], "kind": s["kind"], "claimed_status": s["claimed_status"],
             "created_at": s["created_at"], "accepted_at": s.get("accepted_at"),
             "gates": {"build": s.get("build_verdict"), "fidelity": s.get("fidelity_verdict"), "novelty": s.get("novelty_verdict")},
             "worker_state": s.get("worker_state"), "archive_pr": s.get("archive_pr")}
            for s in submissions]
    probs.sort(key=lambda p: (p["slug"] or "", p["id"]))
    subs.sort(key=lambda s: s["created_at"], reverse=True)
    return {"fetched_at": fetched_at, "problems": probs, "submissions": subs}
