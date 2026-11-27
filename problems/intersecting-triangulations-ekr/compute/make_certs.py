"""Write certificate JSON for N: full list of triangulations, explicit ear-star lower-bound family,
plus any families found by solvers (rc2_hm_*.json, hm_*.json)."""
import json, sys, glob, os
import tri
for N in map(int, sys.argv[1:]):
    D, T = tri.triangulations(N)
    tris = [[list(D[b]) for b in range(len(D)) if m >> b & 1] for m in T]
    ear = [0, 2]
    star = [k for k, t in enumerate(tris) if ear in t]
    cert = {"N": N, "vertices": "polygon vertices 0..N-1 in convex position; a diagonal is [a,b] with a<b",
            "triangulations": tris, "claimed_count": len(tris),
            "lower_bound_family": {"ear": ear, "indices": star, "size": len(star)}}
    extra = {}
    for f in glob.glob(f"rc2_hm_*_N{N}.json") + glob.glob(f"hm_*_N{N}.json"):
        d = json.load(open(f)); extra[os.path.basename(f)] = {"mode": d["mode"], "family": [[list(x) for x in t] for t in d["family"]]}
    cert["nonstar_families"] = extra
    json.dump(cert, open(f"cert_N{N}.json", "w"))
    print(N, len(tris), len(star), list(extra))
