# parallel reflection-equivariant test (pi fixes exactly colour 0, swaps others in pairs)
import sys,time
from multiprocessing import Pool
from structured import equiv
from xp_common import orbits
def job(a):
    k,S=a; n=4*k+1; D=2*k+1; t=time.time()
    sig=lambda v:(v//n)*n+((-(v%n))%n)
    pi=[0]+[c+1 if c%2==1 else c-1 for c in range(1,D)]
    return k,S,equiv(k,S,sig,pi),time.time()-t
if __name__=='__main__':
    k=int(sys.argv[1]); nproc=int(sys.argv[2])
    with Pool(nproc) as p:
        res=list(p.imap_unordered(job,[(k,S) for S in sorted(orbits(k))]))
    for r in sorted(res): print(*r[:3],f'{r[3]:.2f}s')
    print('k',k,'SAT',sum(r[2] for r in res),'of',len(res),'max time',max(r[3] for r in res))
