"""For a ramified (conjugation-fixed, conj acting trivially on residues) prime of
norm p, the residue hypergraph is: vertices F_p, edges = translates of
{0, s, s w} and {0, -s, -s w} (s, w in F_p^*, w != 1; WLOG s = 1 by scaling).
Check 3-colourability (and 2-colourability) for all primes p < PMAX and all w."""
import numpy as np, sys
from sympy import primerange
from core import solve
PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 100
bad3 = []; bad2 = []
for p in primerange(5, PMAX):
    for w in range(2, p):
        E = []
        for d in range(p):
            for s in (1, p - 1):
                e = (d, (d + s) % p, (d + s * w) % p)
                if len(set(e)) == 3:
                    E.append(e)
        E = np.array(E)
        if solve(p, E, 3, timeout=30)[0] != 'SAT':
            bad3.append((p, w))
        if solve(p, E, 2, timeout=30)[0] != 'SAT':
            bad2.append((p, w))
print('primes 5..%d: (p,w) with NO 3-colouring:' % PMAX, bad3)
print('(p,w) with no 2-colouring:', bad2[:40], '... total', len(bad2))
