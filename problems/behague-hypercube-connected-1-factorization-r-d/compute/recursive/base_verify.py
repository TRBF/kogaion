# Independent verifier (pure Python, does not share code with quot*.c) of a base certificate via the
# Covering Lemma: checks (a) C is a proper d-edge-colouring of Cay(F_2^m, A) (= 1-factorization),
# (b) for every colour triple S: Gamma_S connected and the F_2-span of cycle label-vectors has
#     dimension d - rank(A) (= dim ker L).  By the lemma, (a)+(b) <=> lifted 1-factorization of Q_d
#     has every 3-union connected.
import sys,itertools
def rank(vs):
    piv={}
    r=0
    for v in vs:
        while v:
            b=v.bit_length()-1
            if b in piv: v^=piv[b]
            else: piv[b]=v; r+=1; break
    return r
def verify(fn):
    f=open(fn); h=f.readline().split(); m,d=int(h[1]),int(h[3]); A=list(map(int,f.readline().split()[1:]))
    N=1<<m; C=[list(map(int,f.readline().split())) for _ in range(N)]
    assert len(A)==d and all(0<a<N for a in A)
    for y in range(N):
        assert sorted(C[y])==list(range(d)), "not a permutation at %d"%y
        for i in range(d): assert C[y][i]==C[y^A[i]][i], "inconsistent edge"
    target=d-rank(A)
    nbr=[[None]*d for _ in range(N)]
    for y in range(N):
        for i in range(d): nbr[y][C[y][i]]=(y^A[i],i)
    bad=[]
    for S in itertools.combinations(range(d),3):
        pot={0:0}; st=[0]
        while st:
            y=st.pop()
            for c in S:
                z,i=nbr[y][c]
                if z not in pot: pot[z]=pot[y]^(1<<i); st.append(z)
        if len(pot)!=N: bad.append((S,'disconnected base')); continue
        vecs=[pot[y]^pot[nbr[y][c][0]]^(1<<nbr[y][c][1]) for y in range(N) for c in S]
        if rank(vecs)!=target: bad.append((S,'rank'))
    print(fn,"m=%d d=%d: valid 1-factorization of the base; triples failing: %d of %d"%(m,d,len(bad),d*(d-1)*(d-2)//6))
    return bad
for fn in sys.argv[1:]: verify(fn)
