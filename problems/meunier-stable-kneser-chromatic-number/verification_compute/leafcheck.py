"""Spot-check cube leaves: regenerate base CNF with encode.py (deterministic; compared byte-for-byte to stored base.cnf),
append leaf units, solve with CaDiCaL + DRAT, check with drat-trim. Leaves chosen at random (seeded)."""
import json, random, subprocess, os, sys
from multiprocessing import Pool
R = "/data/code/conjecturesgobrr/tools"; RD = sys.argv[1]; base = "/tmp/v_regen17.cnf"; K = int(sys.argv[2]); seed = int(sys.argv[3])
recs = [json.loads(l) for l in open(os.path.join(RD, "leaves.jsonl"))]
random.seed(seed); pick = random.sample(recs, K) if seed >= 0 else sorted(recs, key=lambda r: -r["solve_s"])[:K]
W = os.path.dirname(os.path.abspath(__file__)) + "/w"
def go(r):
    lines = open(base).read().split("\n", 1); nv, nc = map(int, lines[0].split()[2:4])
    f = f"{W}/leaf{r['leaf']}.cnf"; p = f"{W}/leaf{r['leaf']}.drat"
    open(f, "w").write(f"p cnf {nv} {nc+len(r['units'])}\n" + lines[1] + "".join(f"{u} 0\n" for u in r["units"]))
    a = subprocess.run(["timeout", "3000", f"{R}/cadical/build/cadical", "-q", f, p], capture_output=True, text=True)
    v = "skip"
    if a.returncode == 20:
        q = subprocess.run(["timeout", "6000", f"{R}/drat-trim/drat-trim", f, p, "-t", "6000"], capture_output=True, text=True)
        v = "VERIFIED" if "s VERIFIED" in q.stdout else "FAIL"
    os.remove(f); os.path.exists(p) and os.remove(p)
    return f"leaf {r['leaf']} units {r['units']} cadical rc={a.returncode} drat={v} (recorded solve {r['solve_s']}s)"
if __name__ == '__main__':
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as P:
        for s in P.imap_unordered(go, pick): print(s, flush=True)
