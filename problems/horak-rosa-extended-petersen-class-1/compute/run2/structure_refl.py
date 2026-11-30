"""Structured-colouring experiment (observational, not needed for the main result):
does XP(2n,S) admit a colouring with c(sigma e) = pi(c(e)), sigma: x -> -x (both layers),
pi an involution of the 2k+1 colours?  Since spoke 0 is sigma-fixed and the class containing a
sigma-fixed edge must be pi-fixed, and any pi-fixed class must contain spoke 0 (the edge at vertex
(0,1) of a sigma-invariant perfect matching is sigma-fixed), pi has exactly one fixed colour,
so pi is conjugate to (1 2)(3 4)...(2k-1 2k) and this single pi loses no generality.
usage: structure_refl.py K NPROC   -> refl/k{K}.txt lines "S SAT|UNSAT time"; SAT colourings are
written to refl/k{K}_certs.txt in the canonical certificate format (checkable with verify_independent
by pointing it at that file)."""
import sys, time, os
from multiprocessing import Pool
from solve import solve
from xp import orbits, ALPH
def job(a):
    k, S = a; t = time.time(); col, _ = solve(k, S, True)
    return S, col, time.time() - t
if __name__ == '__main__':
    k = int(sys.argv[1]); p = int(sys.argv[2]); os.makedirs('refl', exist_ok=True)
    reps = sorted(orbits(k)); ns = 0
    with Pool(p) as P, open(f'refl/k{k}.txt', 'w') as f, open(f'refl/k{k}_certs.txt', 'w') as g:
        for S, col, t in P.imap_unordered(job, [(k, S) for S in reps]):
            f.write(f"{','.join(map(str,S))} {'SAT' if col else 'UNSAT'} {t:.2f}\n")
            if col:
                ns += 1; g.write(','.join(map(str, S)) + ' ' + ''.join(ALPH[c] for c in col) + '\n')
    print(f'k={k}: reflection-equivariant colouring exists for {ns} of {len(reps)} orbit reps', flush=True)
