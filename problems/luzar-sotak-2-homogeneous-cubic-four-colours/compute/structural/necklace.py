"""Necklaces of 2-poles: poles W_1..W_k in a ring, right port of W_i joined to left port of W_{i+1}.
State on cut edge i: (a,b) = (colour of right port of W_i, colour of left port of W_{i+1}).
Pole W_{i+1} then has p1=b, e1=a, p2=a', e2=b'.  Transfer matrices over a palette of N colours.
Searches products (with N=4 using Real4 and N=NB using Real) for: trace4 == 0 but traceBig > 0."""
import json, itertools, sys
import numpy as np
from poles2 import PATS
FLIP = {'D':'D','PP':'PP','EE':'EE','X1':'X2','X2':'X1','CL':'CL','PE':'PE'}

def pattern(p1, p2, e1, e2):
    t = (p1, p2, e1, e2)
    for name, (eqs, neqs) in PATS.items():
        if all(t[i] == t[j] for i, j in eqs) and all(t[i] != t[j] for i, j in neqs):
            # also all non-listed pairs among the 4 must be consistent with the partition:
            return name
    return None

def check_patterns():
    # each admissible tuple maps to exactly one pattern
    for t in itertools.product(range(4), repeat=4):
        if t[0] == t[2] or t[1] == t[3]: continue
        names = [n for n, (eqs, neqs) in PATS.items() if all(t[i]==t[j] for i,j in eqs) and all(t[i]!=t[j] for i,j in neqs)]
        assert len(names) == 1, (t, names)
check_patterns()

def transfer(R, N):
    S = [(a, b) for a in range(N) for b in range(N) if a != b]
    M = np.zeros((len(S), len(S)), dtype=np.uint8)
    for i, (a, b) in enumerate(S):
        for j, (a2, b2) in enumerate(S):
            if pattern(b, a2, a, b2) in R: M[i, j] = 1
    return M

def bmul(A, B): return (A.astype(np.int64) @ B.astype(np.int64) > 0).astype(np.uint8)

if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    NB = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    K = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    types = {}
    for x in data:
        for flip in (False, True):
            R = tuple(sorted(FLIP[p] if flip else p for p in x['Real']))
            R4 = tuple(sorted(FLIP[p] if flip else p for p in x['Real4']))
            if not R: continue
            types.setdefault((R, R4), (x['g6'], x['ports'], flip, x['m']))
    print(len(types), "types")
    gens = [(transfer(set(R), NB), transfer(set(R4), 4), [t]) for t, (R, R4) in zip(types.values(), types.keys())]
    seen = {}
    frontier = []
    for Mb, M4, w in gens:
        key = (Mb.tobytes(), M4.tobytes())
        if key not in seen: seen[key] = w; frontier.append((Mb, M4, w))
    for length in range(1, K + 1):
        found = 0
        for Mb, M4, w in frontier:
            if np.trace(Mb) > 0 and np.trace(M4) == 0:
                found += 1
                if found <= 5: print("CANDIDATE length", length, w)
        print("length", length, "distinct products", len(seen), "candidates", found, flush=True)
        if length == K: break
        nf = []
        for Mb, M4, w in frontier:
            for Gb, G4, g in gens:
                P, P4 = bmul(Mb, Gb), bmul(M4, G4)
                key = (P.tobytes(), P4.tobytes())
                if key not in seen:
                    seen[key] = w + g; nf.append((P, P4, w + g))
        frontier = nf
