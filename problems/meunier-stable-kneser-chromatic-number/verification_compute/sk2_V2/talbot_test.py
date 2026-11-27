# Adversarial test of Talbot Thm 3 (bound + uniqueness) for kappa>=2 over a range of n>=(kappa+1)r.
# s = kappa+1 (s-stable = kappa-separated). Checks: max intersecting = star; no non-star intersecting family of star size.
import sys
from math import comb
from ortools.sat.python import cp_model
from common import stable_sets
res=[]
for kappa in [2,3,4]:
    s=kappa+1
    for r in [3,4,5]:
        for n in range(s*r, s*r+8):
            V=[frozenset(K) for K in stable_sets(n,r,s)]
            N=len(V)
            if N>400: continue
            star=comb(n-kappa*r-1,r-1)
            def model(nonstar):
                m=cp_model.CpModel(); x=[m.NewBoolVar("") for _ in V]
                for i in range(N):
                    for j in range(i+1,N):
                        if not V[i]&V[j]: m.AddBoolOr([x[i].Not(),x[j].Not()])
                if nonstar:
                    for p in range(1,n+1): m.AddBoolOr([x[i] for i in range(N) if p not in V[i]])
                m.Maximize(sum(x)); so=cp_model.CpSolver(); so.parameters.num_workers=3
                st=so.Solve(m)
                return so.ObjectiveValue() if st==cp_model.OPTIMAL else (None if st==cp_model.INFEASIBLE else 'TIMEOUT')
            a=model(False); h=model(True)
            ok = (a==star) and (h is None or h<star)
            print(dict(kappa=kappa,r=r,n=n,N=N,star=star,alpha=a,h=h,ok=ok),flush=True)
