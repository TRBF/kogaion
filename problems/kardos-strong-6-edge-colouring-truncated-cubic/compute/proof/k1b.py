from k1 import *
sets=list(reps)+[C]
names={o:i for i,o in enumerate(sets)}
good=[[anycompat(O1,R(O2)) for O2 in sets] for O1 in sets]
for i,O in enumerate(sets): print(i,len(O),kind(next(iter(O))) if i<12 else 'C', ''.join('1' if good[i][j] else '.' for j in range(len(sets))))
def oi(s): return names[orb[s]]
def swap(s): a,A,b,B=s; return (b,B,a,A)
# compatible pairs (straight): set of (i,j) orbit-index pairs realized
straight=set(); crossed=set()
for o in reps:
    s=next(iter(o))
    for s2 in ALL:
        if compat(s,s2): straight.add((oi(s),oi(s2)))
        if compat(s,swap(s2)): crossed.add((oi(s),oi(s2)))
print(len(straight),len(crossed))
CI=12
badall=[]
for (i,j) in straight:
    for (k,l) in crossed:
        K1={i,k,CI}; K2={j,l,CI}
        if not any(good[x][y] for x in K1 for y in K2): badall.append((i,j,k,l))
print("bad combos:",len(badall)); print(badall[:30])
