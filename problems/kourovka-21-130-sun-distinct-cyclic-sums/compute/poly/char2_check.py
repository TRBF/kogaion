# Consistency check of the polynomial method in characteristic 2:
# if every Nullstellensatz coefficient is even, there might be (and here we find) an n-subset of
# F_2^k with no good cyclic ordering; if some coefficient is odd, there can be none.
import itertools, sys
def good(A):
    n=len(A); A=list(A)
    first=A[0]
    def dfs(path,used,sums):
        if len(path)==n:
            s=path[-1]^first
            return s not in sums
        for a in A:
            if a in used: continue
            s=path[-1]^a
            if s in sums: continue
            used.add(a); sums.add(s); path.append(a)
            if dfs(path,used,sums): return True
            path.pop(); sums.discard(s); used.discard(a)
        return False
    return dfs([first],{first},set())
k=int(sys.argv[1])
G=range(2**k)
for n in range(4,int(sys.argv[2])+1):
    bad=None; cnt=0
    for B in itertools.combinations(range(1,2**k),n-1):   # WLOG 0 in A (translation)
        A=(0,)+B
        if not good(A):
            cnt+=1
            if bad is None: bad=A
    print("k",k,"n",n,"#bad subsets containing 0:",cnt,"example",bad,flush=True)
