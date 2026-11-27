import random, functools
from lib import *
cmp = lambda a,b: -1 if tri(a,b) else 1
def rev_tri(S): return sorted(S, key=functools.cmp_to_key(cmp), reverse=True)
random.seed(1)
for pre in [(), (0,), (-1,), (0,-1)]:
    bad=0
    for trial in range(3000):
        T=set(random.sample(range(-40,41), random.randint(1,12)))-set(pre)
        Q=list(pre)+rev_tri(T)
        w=unsafe(Q)
        if w: bad+=1; ex=(Q,w)
    print(pre, bad, ex if bad else '')
