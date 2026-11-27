"""Checks: (1) |V|=(sk+2)(k+1)/2 and the (b,eps) parametrisation is k-to-1 onto V;
(2) HM construction H=(St(0) minus {A(0),B(0,k-1)}) + {K}, K={1+ts+[t=k-1]}, is intersecting, non-star, size C(k+1,2)-1;
(3) KG_s(sk+1,k) is the circular complete graph K_{(sk+1)/k} under b = s*a;
(4) range table: (s,k) with 2s>k^2-k-4."""
import itertools, math
def V_(n,s,k):
    return {frozenset(K) for K in itertools.combinations(range(n),k) if all(min((a-b)%n,(b-a)%n)>=s for a,b in itertools.combinations(K,2))}
for s in range(3,12):
  for k in range(2,8):
    n=s*k+2
    if math.comb(n,k)>3e6: continue
    V=V_(n,s,k); assert len(V)==n*(k+1)//2
    reps={}
    for b in range(n):
      for eps in itertools.product(range(3),repeat=k):
        if eps[0]!=0 or any(eps[i]>eps[i+1] for i in range(k-1)): continue
        K=frozenset((b+t*s+eps[t])%n for t in range(k)); assert K in V; reps[K]=reps.get(K,0)+1
    assert set(reps)==V and set(reps.values())=={k}
    St=[L for L in V if 0 in L]; assert len(St)==k*(k+1)//2
    if k>=3:
      K=frozenset(1+t*s+(t==k-1) for t in range(k)); assert K in V and 0 not in K
      dis=[L for L in St if not L&K]
      A0=frozenset(t*s for t in range(k)); B0=frozenset(t*s+(t==k-1) for t in range(k))
      assert set(dis)=={A0,B0}
      H=[L for L in St if L&K]+[K]
      assert len(H)==k*(k+1)//2-1 and all(X&Y for X in H for Y in H) and not frozenset.intersection(*H)
    # (3)
    m=s*k+1; Kb=lambda b: frozenset((b+t*s)%m for t in range(k))
    assert V_(m,s,k)=={Kb(b) for b in range(m)}
    for a in range(m):
      for a2 in range(m):
        d=min((a-a2)%m,(a2-a)%m)
        assert (not (Kb(s*a%m)&Kb(s*a2%m)))==(d>=k)
print("all checks passed")
for k in range(2,9):
    print(k, "s >=", (k*k-k-4)//2+1)
