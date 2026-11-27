"""List the orbits with the fewest good cycles, with an explicit realisation (finite odd-order group, set).
usage: python extremal.py orbits.txt [k]"""
import sys
from realise import realise, pattern_of, PRIMES
fn = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 8
lines = open(fn).read().splitlines()
n = int(lines[0].split('n=')[1].split()[0])
rows = []
for l in lines[1:]:
    p = l.split(); rows.append((int(p[2]), int(p[0]), int(p[1]), int(p[3]), [tuple(map(int, t)) for t in p[4:]]))
rows.sort(key=lambda r: (r[0], -r[1]))
print(f"{fn}: distribution of min #good: lowest values", sorted(set(r[0] for r in rows))[:12])
for ng, size, aut, mx, rels in rows[:K]:
    for p in [101, 103, 107, 109, 113, 127, 1009] + PRIMES:
        gm, el = realise(n, rels, p)
        if len(set(el)) == n and pattern_of(n, gm, el) == set(rels):
            break
    print(f"ngood={ng} |P|={size} |Aut|={aut} maximal={mx} group=Z{' x Z'.join(map(str, gm)) if gm else '0'} set={el}")
