# Independent check via covering criterion: for every triple S, base union Gamma_S connected and
# span of cycle label vectors (in F_2^d, bitmask) has dim d - rank(A).
import sys,itertools
from common import *
def check(path):
    m,d,A,tau=load_cert(path)
    probs=check_base(m,d,A,tau)
    N=1<<m
    rA=f2rank(A); target=d-rA
    # adjacency by colour: nb[y][c]=(z,label)
    nb=[[None]*d for _ in range(N)]
    for y in range(N):
        for i in range(d):
            nb[y][int(tau[y,i])]=(y^A[i],i)
    bad=[]
    for S in itertools.combinations(range(d),3):
        pot=[-1]*N; pot[0]=0; stack=[0]; labels=[]
        while stack:
            y=stack.pop()
            for c in S:
                z,i=nb[y][c]
                lab=pot[y]^(1<<i)
                if pot[z]<0: pot[z]=lab; stack.append(z)
                else:
                    v=lab^pot[z]
                    if v: labels.append(v)
        conn=all(p>=0 for p in pot)
        # sanity: each label must lie in ker L
        for v in labels:
            s=0
            for i in range(d):
                if v>>i&1: s^=A[i]
            assert s==0
        r=f2rank(labels)
        if not conn or r!=target: bad.append((S,conn,r))
    return m,d,rA,probs,bad
if __name__=='__main__':
    for p in sys.argv[1:]:
        m,d,rA,probs,bad=check(p)
        print(p.split('/')[-1],'m',m,'d',d,'rankA',rA,'baseprobs',probs,'badtriples',len(bad),bad[:3],flush=True)
