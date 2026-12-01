import json, sys
from collections import Counter, defaultdict
for fn in sys.argv[1:]:
    R = [json.loads(l) for l in open(fn)]
    ids = [r["cid"] for r in R]
    st = Counter((r["solver_rc"], r.get("drat")) for r in R)
    tot_s = sum(r["solve_s"] for r in R); tot_d = sum(r.get("drat_s", 0) for r in R)
    pb = [r.get("proof_bytes", 0) for r in R]
    perv = defaultdict(int)
    for r in R:
        if r["solver_rc"] == 20 and r.get("drat") == "VERIFIED": perv[r["v"]] += 1
    print(fn, "records", len(R), "distinct", len(set(ids)), "status", dict(st))
    print("  solve s total %.1f max %.2f; drat s total %.1f max %.2f; proof bytes total %.3g max %.3g" % (
        tot_s, max(r["solve_s"] for r in R), tot_d, max(r.get("drat_s", 0) for r in R), sum(pb), max(pb)))
    print("  verified per v", dict(sorted(perv.items())))
