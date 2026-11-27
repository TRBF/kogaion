"""Cheap rigorous upper bound on h_s(n,k) (max non-star intersecting family of cyclically s-stable k-sets of Z_n).
Argument: let F be such a family, A in F. Every C in F meets A, so F = union over a in A of F_a := F ∩ St(a).
Since F is not a star, for each a in A there is B_a in F with a not in B_a, and B_a meets A (F intersecting).
Every C in F_a meets B_a. Hence |F| <= sum_{a in A} max_{B: a notin B, B∩A≠∅} #{C : a in C, C∩B ≠ ∅}.
Maximise over A (up to rotation: A may be assumed to contain 0) -> bound hb >= h. Exact integer arithmetic.
Refinement: C in F_a counted once by assigning C to the smallest a in A∩C: #{C: a in C, C∩B≠∅, C∩{a' in A, a'<a}=∅}.
usage: hm_easy.py s k n1 n2"""
import sys
from kg import build
s, k, n1, n2 = map(int, sys.argv[1:5])
for n in range(n1, n2+1):
    V, masks, E, adj = build(n, k, s, check=False)
    N = len(V); c = n - s*k + s - 1
    best = 0
    for A in range(N):
        mA = masks[A]
        if not mA & 1: continue  # rotation: WLOG 0 in A
        els = sorted(V[A]); tot = 0
        for idx, a in enumerate(els):
            prior = sum(1 << x for x in els[:idx])
            Ca = [masks[C] for C in range(N) if masks[C] >> a & 1 and masks[C] & prior == 0]
            m = 0
            for B in range(N):
                mb = masks[B]
                if mb >> a & 1 or mb & mA == 0: continue
                cnt = sum(1 for mc in Ca if mc & mb)
                if cnt > m: m = cnt
            tot += m
        best = max(best, tot)
    print(f"s={s} k={k} n={n} |V|={N} c={c} hm_easy_ub={best} c*ub={c*best} counting_ok={c*best < N}", flush=True)
