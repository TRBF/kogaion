"""n=2k: find cyclic orderings of {0..n-1} whose sum set is {k-1..3k-1} minus {2k-1} (DFS)."""
import sys
def search(n, maxsol=6):
    k=n//2; target=set(range(k-1,3*k))-{2*k-1}
    sols=[]
    order=[0]; used={0}; S=set()
    def dfs():
        if len(sols)>=maxsol: return
        if len(order)==n:
            s=order[-1]+order[0]
            if s in target and s not in S: sols.append(tuple(order))
            return
        for x in range(n):
            if x in used: continue
            s=order[-1]+x
            if s in target and s not in S:
                order.append(x); used.add(x); S.add(s)
                dfs()
                order.pop(); used.discard(x); S.discard(s)
    dfs(); return sols
for n in range(4,23,2):
    sols=search(n,4); print(n, sols)
