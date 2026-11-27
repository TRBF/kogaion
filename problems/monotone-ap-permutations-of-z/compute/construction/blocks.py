"""Block layouts: B_1=[-R1,R1], B_n = {R_{n-1}<|x|<=R_n}, each block listed in a binary order
(random preferences, or Ho's <| / its reverse), orientations random.  Lemma 4 of the attempt
predicts a monotone 4-AP of the form (a,b,2b-a,3b-2a) with a in {0,1}."""
import random, sys, functools
from lib import has_mono4
def binorder(S, pref):
    def key(x):
        k = []
        for d in range(40):
            node = (d, x % (1 << d)); bit = (x >> d) & 1
            p = pref.setdefault(node, random.randint(0, 1))
            k.append(0 if bit == p else 1)
        return k
    return sorted(S, key=key)
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
base = float(sys.argv[1])
R = [3]; 
while R[-1] < 30000: R.append(int(R[-1] * base) + 1)
L = []
prev = -1
for n, r in enumerate(R):
    S = [x for x in range(-r, r + 1) if abs(x) > prev] if n else list(range(-r, r + 1))
    pref = {}
    B = binorder(S, pref)
    if random.random() < .5: B.reverse()
    L += B; prev = r
print('base', base, 'len', len(L), 'first mono4', has_mono4(L[:20000]))
