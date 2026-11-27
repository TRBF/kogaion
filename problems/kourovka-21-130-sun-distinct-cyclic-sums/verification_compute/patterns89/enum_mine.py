"""Verifier's independent BFS enumeration of S_n-orbits of closed consistent patterns.
usage: python enum_mine.py n nproc outfile"""
import sys, time, math
from multiprocessing import Pool
from common import Ctx
n = int(sys.argv[1]); C = Ctx(n)

def autf(m):
    return C.aut(m)

def work(m):
    ch = C.children(m)
    return (len(ch) == 0, {C.canon(c) for c in ch})

if __name__ == '__main__':
    t0 = time.time()
    seen = {0}; maximal = set(); frontier = [0]; gen = 0
    with Pool(int(sys.argv[2])) as pool:
        while frontier:
            new = []
            for m, (mx, ks) in zip(frontier, pool.imap(work, frontier, chunksize=8)):
                if mx: maximal.add(m)
                for k in ks:
                    if k not in seen: seen.add(k); new.append(k)
            gen += 1
            print(f"gen {gen}: frontier {len(frontier)} -> new {len(new)}, total {len(seen)}, t={time.time()-t0:.0f}s", flush=True)
            frontier = new
        auts = pool.map(autf, sorted(seen), chunksize=64)
    S = sorted(seen)
    lab = sum(math.factorial(n) // a for a in auts)
    labmax = sum(math.factorial(n) // a for m, a in zip(S, auts) if m in maximal)
    with open(sys.argv[3], 'w') as f:
        for m, a in zip(S, auts):
            f.write(f"{m:x} {a} {int(m in maximal)}\n")
    print(f"mine n={n}: orbits={len(S)} labelled={lab} maximal={len(maximal)} labelled_maximal={labmax} time={time.time()-t0:.0f}s")
