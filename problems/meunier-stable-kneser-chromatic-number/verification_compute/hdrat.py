"""Verifier: DRAT-certified 'no non-star intersecting family of size >= h+1' with my own encoding
(seqcounter cardinality, no symmetry breaking). usage: hdrat.py s k n h"""
import sys, subprocess, os
from pysat.card import CardEnc, EncType
from vkg import verts
s, k, n, h = map(int, sys.argv[1:5]); V = verts(n, k, s); N = len(V); R = "/data/code/conjecturesgobrr/tools"
cl = [[-(a+1), -(b+1)] for a in range(N) for b in range(a+1, N) if not (V[a] & V[b])]
cl += [[a+1 for a in range(N) if i not in V[a]] for i in range(n)]
cl += CardEnc.atleast(lits=list(range(1, N+1)), bound=h+1, top_id=N, encoding=EncType.seqcounter).clauses
nv = max(abs(l) for c in cl for l in c)
f = f"w/h_{s}_{k}_{n}.cnf"; open(f, "w").write(f"p cnf {nv} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl))
r = subprocess.run([f"{R}/cadical/build/cadical", "-q", f, f + ".drat"], capture_output=True)
q = subprocess.run([f"{R}/drat-trim/drat-trim", f, f + ".drat", "-t", "5000"], capture_output=True, text=True) if r.returncode == 20 else None
print(f"s={s} k={k} n={n} N={N} 'family of size >= {h+1}' cadical rc={r.returncode} drat={'VERIFIED' if q and 's VERIFIED' in q.stdout else 'n/a'}; c*h={(n-s*k+s-1)*h} vs N={N}")
os.remove(f); os.path.exists(f + ".drat") and os.remove(f + ".drat")
