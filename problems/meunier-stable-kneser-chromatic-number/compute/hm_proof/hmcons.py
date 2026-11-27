import itertools
def V_(s,k):
    n=s*k+2
    return n,[frozenset(K) for K in itertools.combinations(range(n),k) if all(min((a-b)%n,(b-a)%n)>=s for a,b in itertools.combinations(K,2))]
for s in range(3,10):
  for k in range(3,8):
    if s*k>45: continue
    n,V=V_(s,k); St=[L for L in V if 0 in L]
    best=min((sum(1 for L in St if not L&K),sorted(K)) for K in V if 0 not in K)
    print(s,k,len(St),best)
