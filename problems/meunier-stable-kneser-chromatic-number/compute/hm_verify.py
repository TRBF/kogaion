"""Independent certification of the Hilton-Milner-type number h_s(n,k) := max size of an intersecting
family of cyclically s-stable k-subsets of Z_n NOT contained in any star (h=0 if none exists).
Different code path from alpha_hm.py: brute-force vertex enumeration, pysat totalizer cardinality
encoding, CaDiCaL binary + DRAT proof checked by drat-trim for 'no such family of size h+1', and an
explicit witness family of size h (checked directly).
usage: hm_verify.py s k n h   (h=-1: threshold mode, prove h <= floor((|V|-1)/c) only)"""
import sys, itertools, subprocess, os, time, json
from pysat.card import CardEnc, EncType
from pysat.formula import CNF
R = "/data/code/conjecturesgobrr/tools"
s, k, n, h = map(int, sys.argv[1:5])
V = [K for K in itertools.combinations(range(n), k)
     if all(min((a-b) % n, (b-a) % n) >= s for a, b in itertools.combinations(K, 2))]
N = len(V)
def cnf_for(m):
    F = CNF()
    for a in range(N):
        for b in range(a+1, N):
            if not set(V[a]) & set(V[b]): F.append([-(a+1), -(b+1)])
    for i in range(n): F.append([a+1 for a in range(N) if i not in V[a]])
    # rotation symmetry breaking (sound: rotating a non-star intersecting family keeps it one; some member can be
    # rotated to contain 0): some chosen set contains 0
    F.append([a+1 for a in range(N) if 0 in V[a]])
    if m > 0:
        F.extend(CardEnc.atleast(lits=list(range(1, N+1)), bound=m, top_id=N, encoding=EncType.totalizer).clauses)
    return F
wd = f"/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute/runs/hm_s{s}_k{k}_n{n}"
os.makedirs(wd, exist_ok=True)
c_ = n-s*k+s-1
if h < 0:   # threshold mode: only prove h <= floor((N-1)/c), which is exactly what the counting step needs
    h = (N - 1) // c_
    thr = True
else:
    thr = False
res = {"s": s, "k": k, "n": n, "N": N, "h": h, "c": c_, "mode": "threshold(h is an upper bound)" if thr else "exact"}
# (1) witness of size h (if h>0)
if h > 0 and not thr:
    F = cnf_for(h); F.to_file(f"{wd}/ge{h}.cnf")
    r = subprocess.run([f"{R}/cadical/build/cadical", "-q", f"{wd}/ge{h}.cnf"], capture_output=True, text=True)
    lits = set(int(x) for l in r.stdout.splitlines() if l.startswith("v") for x in l.split()[1:])
    fam = [V[a] for a in range(N) if a+1 in lits]
    assert r.returncode == 10 and len(fam) >= h
    assert all(set(A) & set(B) for A in fam for B in fam), "not intersecting"
    assert all(any(i not in A for A in fam) for i in range(n)), "is a star"
    res["witness"] = [list(A) for A in fam]
# (2) no family of size h+1: UNSAT + DRAT
F = cnf_for(h+1); F.to_file(f"{wd}/ge{h+1}.cnf")
t0 = time.time()
r = subprocess.run([f"{R}/cadical/build/cadical", "-q", f"{wd}/ge{h+1}.cnf", f"{wd}/ge{h+1}.drat"], capture_output=True, text=True)
res["unsat_rc"] = r.returncode; res["solve_s"] = round(time.time()-t0, 2)
if r.returncode == 20:
    q = subprocess.run([f"{R}/drat-trim/drat-trim", f"{wd}/ge{h+1}.cnf", f"{wd}/ge{h+1}.drat", "-t", "20000"], capture_output=True, text=True)
    res["drat"] = "VERIFIED" if "s VERIFIED" in q.stdout else "FAIL"
for f in os.listdir(wd):
    if f.endswith(".drat") or f.endswith(".cnf"): os.remove(os.path.join(wd, f))
res["counting_proof"] = (res["c"] * h < N) and res.get("drat") == "VERIFIED"
json.dump(res, open(f"{wd}/result.json", "w"))
print({k_: v for k_, v in res.items() if k_ != "witness"})
