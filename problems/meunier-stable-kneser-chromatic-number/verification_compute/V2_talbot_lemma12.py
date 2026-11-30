"""Check Talbot Lemma 12 first claim's combinatorial core: for every A in [n]_k^(r) missing {1,k+2}
there is B in A*_{1,k+2} disjoint from A. Also test Talbot's specific B={1,k+2,a3-1,...,ar-1}."""
import itertools
def sep(S,n,k):
    S=sorted(S); return all((S[(i+1)%len(S)]-S[i])%n>k for i in range(len(S))) if len(S)>1 else True
bad_specific=0; bad_exist=0
for k in (2,3):
  for r in (3,4):
    for n in range((k+1)*r+1,(k+1)*r+8):
      fam=[set(c) for c in itertools.combinations(range(1,n+1),r) if sep(c,n,k)]
      S12=[B for B in fam if 1 in B and k+2 in B]
      for A in fam:
        if 1 in A or k+2 in A: continue
        a=sorted(A); Bs=set([1,k+2]+[x-1 for x in a[2:]])
        if not(len(Bs)==r and sep(Bs,n,k) and not(Bs&A)): bad_specific+=1; ex=(k,r,n,a)
        if not any(not(B&A) for B in S12): bad_exist+=1; print("NO B exists",k,r,n,a)
print("specific-B failures:",bad_specific,"example",ex if bad_specific else None,"; existence failures:",bad_exist)
