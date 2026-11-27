"""Insertion analysis. Group = Z_{m1} x ... (odd). For A and x in A, A' = A\{x}:
 - good cycles of A' (all), and for each, B = {v in A': v+x in S(cycle)}, #good insertion positions
   = #cycle edges with both ends outside B.
Questions:
 Q1 (plain induction, all x): is there some x s.t. EVERY good cycle of A' extends?  ("x universally insertable")
 Q2 (weak): for every x, does SOME good cycle of A' extend?
 Q3: does SOME x have some extendable good cycle (needed for induction with 'exists' hypothesis)?
 Also: max |B| / (n-1) and min over cycles of #good positions.
"""
import itertools, random, sys
from collections import Counter

def make_group(mods):
    els = list(itertools.product(*[range(m) for m in mods]))
    idx = {e:i for i,e in enumerate(els)}
    add = [[idx[tuple((a+b)%m for a,b,m in zip(e,f,mods))] for f in els] for e in els]
    return els, add

def good_cycles(A, add):
    A=list(A); n=len(A); out=[]
    first=A[0]
    for perm in itertools.permutations(A[1:]):
        if perm[0]>perm[-1]: continue
        c=(first,)+perm
        s=[add[c[i]][c[(i+1)%n]] for i in range(n)]
        if len(set(s))==n: out.append((c,s))
    return out

def analyse(A, add):
    res={}
    for x in A:
        Ap=[a for a in A if a!=x]
        gc=good_cycles(Ap, add)
        ext=0; minpos=None; maxB=0
        for c,s in gc:
            S=set(s); m=len(c)
            B={v for v in c if add[v][x] in S}
            pos=sum(1 for i in range(m) if c[i] not in B and c[(i+1)%m] not in B)
            maxB=max(maxB,len(B))
            if pos>0: ext+=1
            minpos=pos if minpos is None else min(minpos,pos)
        res[x]=(len(gc),ext,minpos,maxB)
    return res

if __name__=="__main__":
    random.seed(1)
    groups=[(11,),(13,),(15,),(17,),(19,),(23,),(3,3),(3,9),(5,5),(3,3,3)]
    summary=Counter()
    worst=[]
    for mods in groups:
        els,add=make_group(mods); N=len(els)
        for n in range(5,9):
            if n>N: continue
            trials=[]
            allsub=list(itertools.combinations(range(N),n)) if (N<=13 and n<=6) else None
            if allsub: trials=allsub
            else: trials=[tuple(sorted(random.sample(range(N),n))) for _ in range(60 if n<=7 else 15)]
            for A in trials:
                r=analyse(A,add)
                q1=any(v[0]>0 and v[1]==v[0] for v in r.values())
                q2=all(v[1]>0 for v in r.values())
                q3=any(v[1]>0 for v in r.values())
                frac=min(v[1]/v[0] for v in r.values() if v[0]>0)
                summary[(n,'Q1')]+=q1; summary[(n,'Q2')]+=q2; summary[(n,'Q3')]+=q3; summary[(n,'tot')]+=1
                if not q1: worst.append((mods,n,[els[a] for a in A]))
        print(mods, dict(summary), flush=True)
    print("examples failing Q1 (no universally insertable x):", worst[:6])
