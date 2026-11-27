# Structured colourings:
#  (a) rotation-equivariant: c(rho e) = pi(c(e)), rho: x->x+1, for every cycle type of pi with all cycle
#      lengths dividing n (k<=3 sanity check of the impossibility argument; no symmetry-breaking units used).
#  (b) reflection-equivariant: c(sigma e) = pi(c(e)), sigma: x->-x, pi = (1 2)(3 4)...(2k-1 2k) fixing 0.
import sys,time,json,itertools
from solve_all import encode
from xp_common import xp_edges,orbits
from pysat.solvers import Solver
def base(k,E):
    D=2*k+1; var=lambda i,c:i*D+c+1
    cl,_,_=encode(k,E); nfix=len([1 for c in cl if len(c)==1]); cl=[c for c in cl if len(c)>1]  # drop symmetry-breaking units
    return cl,var
def equiv(k,S,emap,pi):
    E=xp_edges(k,S); idx={frozenset(e):i for i,e in enumerate(E)}; D=2*k+1
    cl,var=base(k,E)
    for i,(u,v) in enumerate(E):
        j=idx[frozenset((emap(u),emap(v)))]
        for c in range(D): cl.append([-var(i,c),var(j,pi[c])])
    with Solver(name='cadical195',bootstrap_with=cl) as s: return s.solve()
def partitions_div(m,n):
    # multisets of cycle lengths (each dividing n) summing to m
    divs=[d for d in range(1,m+1) if n%d==0]
    def rec(r,mx):
        if r==0: yield []; return
        for d in divs:
            if d<=min(r,mx): 
                for p in rec(r-d,d): yield [d]+p
    return list(rec(m,m))
def perm_from(ct):
    pi=[];s=0
    for L in ct:
        pi+= [s+((j+1)%L) for j in range(L)]; s+=L
    return pi
if __name__=="__main__":
    mode=sys.argv[1]; ks=list(map(int,sys.argv[2:]))
    for k in ks:
        n=4*k+1
        for S in sorted(orbits(k)):
            t=time.time()
            if mode=='rot':
                rho=lambda v:(v//n)*n+((v%n)+1)%n
                res={tuple(ct):equiv(k,S,rho,perm_from(ct)) for ct in partitions_div(2*k+1,n)}
                print(k,S,'rotation-equivariant:',res,flush=True)
            else:
                sig=lambda v:(v//n)*n+((-(v%n))%n)
                pi=[0]+[c+1 if c%2==1 else c-1 for c in range(1,2*k+1)]
                print(k,S,'reflection-equivariant SAT:',equiv(k,S,sig,pi),f'{time.time()-t:.2f}s',flush=True)
    