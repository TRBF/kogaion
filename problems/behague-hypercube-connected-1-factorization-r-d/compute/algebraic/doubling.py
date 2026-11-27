"""Doubling construction Q_n -> Q_{n+1}.
Given 1-factorization col (col[x][i] = colour of edge x--x^e_i) of Q_n and a matching S
(each edge of S keeps its colour), define on Q_{n+1} (new coordinate n, new colour n):
  edge e x {0,1} for e not in S : colour col(e)
  edge e x {0,1} for e in S     : colour n
  cross edge at v, v in V(S) matched by S-edge of colour a : colour a
  cross edge at v, v not in V(S): colour n
"""
import sys, itertools, subprocess, numpy as np, random
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def directional(n): return [[i for i in range(n)] for x in range(1<<n)]
def double(col, n, S):
    N=1<<n; mate={}
    for (x,i) in S: mate[x]=i; mate[x^(1<<i)]=i
    new=[[None]*(n+1) for _ in range(2*N)]
    for z in range(2):
        for x in range(N):
            X=x|(z<<n)
            for i in range(n):
                new[X][i]= n if mate.get(x)==i else col[x][i]
            new[X][n]= col[x][mate[x]] if x in mate else n
    return new
def check(col, n):
    N=1<<n; U=[];W=[];C=[]
    for x in range(N):
        for i in range(n):
            y=x^(1<<i)
            if x<y: U.append(x);W.append(y);C.append(col[x][i]); assert col[x][i]==col[y][i]
    for x in range(N): assert sorted(col[x])==list(range(n))
    U=np.array(U);W=np.array(W);C=np.array(C); bad=0
    for T in itertools.combinations(range(n),3):
        m=np.isin(C,T); A=coo_matrix((np.ones(m.sum()),(U[m],W[m])),shape=(N,N))
        if connected_components(A,directed=False)[0]!=1: bad+=1
    return bad
def write(col,n,fn):
    with open(fn,'w') as f:
        f.write(f"{n}\n"); 
        for r in col: f.write(' '.join(map(str,r))+'\n')
def find_S(col,n,seed,iters):
    write(col,n,'/tmp/_col.txt')
    p=subprocess.run(['./ssearch','/tmp/_col.txt',str(seed),str(iters)],capture_output=True,text=True)
    if p.returncode!=0: return None
    return [tuple(map(int,l.split())) for l in p.stdout.split('\n') if l.strip()]
if __name__=='__main__':
    n=int(sys.argv[1]); top=int(sys.argv[2])
    col=directional(n)
    while n<top:
        S=find_S(col,n,1,int(sys.argv[3]) if len(sys.argv)>3 else 20000)
        if S is None: print('no S found at n',n); break
        cols=[col[x][i] for (x,i) in S]
        print('n',n,'|S|',len(S),'colours in S',sorted(set(cols)), flush=True)
        col=double(col,n,S); n+=1
        print('  Q_%d bad triples:'%n, check(col,n), flush=True)
        write(col,n,f'dbl_q{n}.txt'); 
        with open(f'dbl_S{n-1}.txt','w') as f: f.write('\n'.join(f'{x} {i}' for x,i in S))
