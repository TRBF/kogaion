# Independent 15x35 rectangle-free 5-colouring from a packing of PG(3,2) into 7 spreads (KTS(15)).
import itertools, sys
pts=list(range(1,16))
lines=sorted({frozenset((a,b,a^b)) for a in pts for b in pts if a<b}, key=sorted)
assert len(lines)==35
spreads=[s for s in itertools.combinations(range(35),5) if len(set().union(*[lines[i] for i in s]))==15]
print('spreads',len(spreads))
def pack(used, chosen):
    if len(chosen)==7: return chosen
    first=min(i for i in range(35) if i not in used)
    for s in spreads:
        if first in s and not (set(s)&used):
            r=pack(used|set(s), chosen+[s])
            if r: return r
    return None
P=pack(set(),[])
print('packing',P)
cols=[(s,c) for s in P for c in range(5)]
grid=[[None]*35 for _ in range(15)]
for j,(s,c) in enumerate(cols):
    for i,li in enumerate(s):
        for p in lines[li]: grid[p-1][j]=(i+c)%5
assert all(x is not None for r in grid for x in r)
def rects(g):
    R=len(g);C=len(g[0]);bad=0
    for r1,r2 in itertools.combinations(range(R),2):
        for c1,c2 in itertools.combinations(range(C),2):
            if g[r1][c1]==g[r1][c2]==g[r2][c1]==g[r2][c2]: bad+=1
    return bad
print('15x35 rects',rects(grid))
g13=grid[:13]
print('13x35 rects',rects(g13), 'dims',len(g13),len(g13[0]))
open('grid_15x35.txt','w').write('\n'.join(''.join(map(str,r)) for r in grid)+'\n')
open('grid_13x35.txt','w').write('\n'.join(''.join(map(str,r)) for r in g13)+'\n')
