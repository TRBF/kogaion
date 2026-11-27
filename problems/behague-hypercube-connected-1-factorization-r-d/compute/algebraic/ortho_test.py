"""psi-squares L(u,w)=u^psi(u^w), psi an orthomorphism of F_2^m. Invariant under
(u,w,c)->(u+t,w+t,c+t), so it suffices to test triples containing colour 0."""
import itertools, sys
from latin_search import deficit
from latin_lift import is_latin
def psi_square(psi, N):
    return [[u ^ psi[u ^ w] for w in range(N)] for u in range(N)]
def is_ortho(psi, N):
    return sorted(psi)==list(range(N)) and sorted(s^psi[s] for s in range(N))==list(range(N))
def bad_with0(L, N, stop=None):
    bad=[]
    for c2,c3 in itertools.combinations(range(1,N),2):
        d = deficit(L,N,{0,c2,c3})
        if d: 
            bad.append(((0,c2,c3),d))
            if stop and len(bad)>=stop: break
    return bad
