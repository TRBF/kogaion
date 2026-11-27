# generic backtracking solver for rainbow Hamilton cycle in sum-colouring of K_A, A subset of G = Z_{m1} x ... (tuples)
import sys
def add(a,b,mods): return tuple((x+y)%m for x,y,m in zip(a,b,mods))
def solve(A, mods, first=None, limit=None):
    A=[tuple(a) for a in A]; n=len(A)
    start=A[0]; used={start}; path=[start]; sums=set()
    def rec():
        if len(path)==n:
            s=add(path[-1],start,mods)
            return s not in sums
        for b in A:
            if b in used: continue
            s=add(path[-1],b,mods)
            if s in sums: continue
            used.add(b); path.append(b); sums.add(s)
            if rec(): return True
            used.discard(b); path.pop(); sums.discard(s)
        return False
    return list(path) if rec() else None
if __name__=="__main__":
    for m in [7,9,11,13,15]:
        A=[(i,) for i in range(m-1)]
        p=solve(A,(m,))
        print(m,[x[0] for x in p])
