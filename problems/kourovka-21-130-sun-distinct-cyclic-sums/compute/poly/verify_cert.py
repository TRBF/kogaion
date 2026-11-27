# Independent re-verification of certificate coefficients (pure Python, different grid):
# grids C_i = first t_i+1 entries of a random list L of distinct residues mod a prime q,
# compare  sum F(c)/prod phi'(c_i)  (mod q)  with the claimed integer coefficient mod q.
import random, sys
q=(1<<61)-1
CERT={
 ('cyc0',4,(2,2,1)):-4, ('cyc0',5,(3,3,2,3)):24, ('cyc0',5,(3,3,3,2)):32,
 ('cyc0',6,(4,4,4,4,3)):520, ('cyc',6,(5,5,4,2,5,3)):476,
 ('cyc0',7,(5,5,5,4,5,5)):-16756, ('cyc0',7,(5,5,5,5,5,4)):-17042,
 ('cyc0',8,(6,6,6,6,6,6,5)):-1104264, ('cyc',8,(7,7,7,7,7,6,4,3)):2270792,
 ('cyc0',9,(7,7,7,7,7,7,7,6)):137176976, ('cyc0',9,(7,7,7,7,6,7,7,7)):229104212,
 ('cyc0',10,(8,8,8,8,8,8,8,8,7)):30955393332, ('cyc',10,(9,9,9,9,9,9,9,7,8,2)):571397289503,
 ('cyc0',11,(9,9,9,9,9,9,9,9,9,8)):-11098103614834, ('cyc0',11,(9,9,9,9,9,8,9,9,9,9)):-57741547347212,
}
def F(mode,n,y):
    x=((0,)+tuple(y)) if mode=='cyc0' else tuple(y)
    s=[(x[i]+x[(i+1)%n]) for i in range(n)]
    r=1
    for i in range(len(y)):
        for j in range(i+1,len(y)): r=r*(y[j]-y[i])%q
    for i in range(n):
        for j in range(i+1,n):
            if (j-i)%n not in (1,n-1): r=r*(s[j]-s[i])%q
    return r
def coeff(mode,n,t,L):
    m=len(t)
    inv=[[pow(eval_phi(L[:t[i]+1],c),q-2,q) for c in range(t[i]+1)] for i in range(m)]
    tot=0
    def rec(k,idx,used):
        nonlocal tot
        if k==m:
            y=[L[j] for j in idx]; w=F(mode,n,y)
            for i,j in enumerate(idx): w=w*inv[i][j]%q
            tot=(tot+w)%q; return
        for j in range(t[k]+1):
            if j not in used:
                used.add(j); idx.append(j); rec(k+1,idx,used); idx.pop(); used.discard(j)
    rec(0,[],set()); return tot
def eval_phi(C,ci):
    c=C[ci]; r=1
    for d in C:
        if d!=c: r=r*(c-d)%q
    return r
maxn=int(sys.argv[1]); random.seed(12345)
for (mode,n,t),c in CERT.items():
    if n>maxn: continue
    L=random.sample(range(1,10**15),n)
    v=coeff(mode,n,t,L)
    print(mode,n,t,c, "OK" if v==c%q else "MISMATCH", flush=True)
