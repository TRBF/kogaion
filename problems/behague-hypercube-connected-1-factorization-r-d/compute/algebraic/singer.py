"""Latin squares over GF(2^m) equivariant under the Singer group: L(lu,lw)=l L(u,w).
L(0,0)=0, L(0,w)=kappa*w, L(u,w)=u*f(w/u) (u!=0).  Test algebraic f."""
import itertools, sys
from gf import GF
from latin_search import deficit
from latin_lift import is_latin
def build(F,f,kappa):
    N=F.q; L=[[0]*N for _ in range(N)]
    for w in range(N): L[0][w]=F.mul(kappa,w)
    for u in range(1,N):
        iu=F.inv(u)
        for w in range(N): L[u][w]=F.mul(u,f[F.mul(w,iu)])
    return L
def latin_ok(F,f,kappa):
    N=F.q
    if sorted(f)!=list(range(N)) or f[0]==0: return False
    g=[F.mul(f[z],F.inv(z)) for z in range(1,N)]
    return sorted(g+[kappa])==list(range(N))
def nbad(F,L,stop=1):
    N=F.q; bad=0
    reps=[(0,1,c) for c in range(2,N)]+[(1,b,c) for b,c in itertools.combinations(range(2,N),2)]
    # triples up to scaling: those containing 0 -> (0,1,c); not containing 0 -> scale to contain 1
    for T in reps:
        if deficit(L,N,set(T)):
            bad+=1
            if bad>=stop: return bad
    return bad
if __name__=='__main__':
    m=int(sys.argv[1]); F=GF(m); N=F.q; good=0; tried=0
    fam=sys.argv[2]
    for a in range(1,N):
      for b in range(N):
        for e in ([int(x) for x in sys.argv[3].split(',')] if fam=='pow' else [-1]):
          if fam=='pow': f=[F.mul(a,F.pw(z,e))^b for z in range(N)]
          else: f=[F.mul(a,F.inv(z^b) if z^b else 0)^c for c in [0] for z in range(N)]
          for kappa in range(1,N):
            if not latin_ok(F,f,kappa): continue
            tried+=1
            L=build(F,f,kappa); assert is_latin(L,N)
            if nbad(F,L)==0:
                good+=1; print('GOOD',fam,'a',a,'b',b,'e',e,'kappa',kappa,flush=True)
    print('m',m,fam,'latin candidates',tried,'good',good)
