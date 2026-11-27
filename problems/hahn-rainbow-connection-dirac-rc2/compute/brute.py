"""Independent brute force: enumerate all 2^(m-1) colourings (edge 0 fixed red)
with numpy bit tricks; count valid ones (|E|<=MAXCOUNT) or stop at first valid.
Uses only adjacency lists from a hand-written graph6 parser (no networkx)."""
import sys, numpy as np
MAXCOUNT=int(sys.argv[2]) if len(sys.argv)>2 else 22
def parse(s):
    n=ord(s[0])-63; bits=[]
    for ch in s[1:]:
        x=ord(ch)-63; bits+= [(x>>(5-i))&1 for i in range(6)]
    A=[[0]*n for _ in range(n)]; k=0
    for j in range(1,n):
        for i in range(j):
            if bits[k]: A[i][j]=A[j][i]=1
            k+=1
    return n,A
def run(s):
    n,A=parse(s)
    E=[(i,j) for i in range(n) for j in range(i+1,n) if A[i][j]]; m=len(E)
    if m==n*(n-1)//2: return None
    idx={e:k for k,e in enumerate(E)}
    ei=lambda a,b: idx[(min(a,b),max(a,b))]
    pairs=[[(ei(u,w),ei(w,v)) for w in range(n) if A[u][w] and A[w][v]] for u in range(n) for v in range(u+1,n) if not A[u][v]]
    total=0; first=None
    CH=1<<20; N=1<<(m-1)
    for start in range(0,N,CH):
        c=np.arange(start,min(N,start+CH),dtype=np.int64)<<1   # edge0 bit = 0
        ok=np.ones(len(c),dtype=bool)
        for P in pairs:
            r=np.zeros(len(c),dtype=bool)
            for a,b in P: r|= ((c>>a)&1)!=((c>>b)&1)
            ok&=r
        cnt=int(ok.sum()); total+=cnt
        if cnt and m>MAXCOUNT: return ('found',m,None)
    return ('count',m,total*2)  # times 2 for colour swap
if __name__=='__main__':
    res=[]
    for l in open(sys.argv[1]):
        l=l.strip()
        if not l: continue
        r=run(l)
        if r is None: continue
        res.append((r,l))
        if (r[0]=='count' and r[2]==0): print('NO COLOURING',l,flush=True)
    cs=[(r[2]/2**r[1],r[2],r[1],l) for r,l in res if r[0]=='count']
    print(sys.argv[1],'graphs',len(res),'counted',len(cs),'found-only',len(res)-len(cs),'zero',sum(1 for c in cs if c[1]==0))
    for x in sorted(cs)[:8]: print('fraction %.5f count %d m %d %s'%x)
