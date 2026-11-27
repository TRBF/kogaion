import sys, subprocess, itertools, numpy as np
from doubling import double, write, check, directional, find_S
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def valid(col,n,S):
    """check (1),(2) for matching S (list of (x,i)) in Q_n."""
    N=1<<n; inS=set()
    for (x,i) in S: inS.add((min(x,x^(1<<i)),i))
    U=[];W=[];C=[];Sm=[]
    for x in range(N):
        for i in range(n):
            y=x^(1<<i)
            if x<y: U.append(x);W.append(y);C.append(col[x][i]);Sm.append((x,i) in inS)
    U=np.array(U);W=np.array(W);C=np.array(C);Sm=np.array(Sm)
    bad=[]
    for T in itertools.combinations(range(n),2):
        m=np.isin(C,T)|Sm
        if connected_components(coo_matrix((np.ones(m.sum()),(U[m],W[m])),shape=(N,N)),directed=False)[0]!=1: bad.append(T)
    for T in itertools.combinations(range(n),3):
        m0=np.isin(C,T); m=m0&~Sm
        if connected_components(coo_matrix((np.ones(m.sum()),(U[m],W[m])),shape=(N,N)),directed=False)[0]!=1 or not (m0&Sm).any(): bad.append(T)
    return bad
def find_R(colp,n1,S0,seed,iters):
    write(colp,n1,'/tmp/_colp.txt')
    with open('/tmp/_forced.txt','w') as f: f.write('\n'.join(f'{x} {i}' for x,i in S0))
    p=subprocess.run(['./ssearch2','/tmp/_colp.txt',str(seed),str(iters),'/tmp/_forced.txt'],capture_output=True,text=True)
    if p.returncode!=0: return None
    return [tuple(map(int,l.split())) for l in p.stdout.split('\n') if l.strip()]
if __name__=='__main__':
    n=int(sys.argv[1]); L=open(f'dbl_q{n}.txt').read().split('\n'); col=[list(map(int,l.split())) for l in L[1:] if l.strip()]
    # walk up with plain doubling to level n0
    S=find_S(col,n,1,20000)
    print('level',n,'S valid:',valid(col,n,S)==[])
    colp=double(col,n,S)
    S0=[(x,i) for (x,i) in S]  # S^0 : copy 0 coordinates same ints
    Sp=find_R(colp,n+1,S0,1,40000)
    if Sp is None: print('no compatible R'); sys.exit()
    R=[(x&((1<<n)-1),i) for (x,i) in Sp if (x>>n)&1 and i<n]
    print('found R size',len(R),' S size',len(S),' R valid for F?',valid(col,n,R)==[])
    # propagation test
    for lev in range(3):
        N=1<<n
        SA=[(x,i) for (x,i) in S]+[(x|N,i) for (x,i) in R]
        RA=[(x,i) for (x,i) in R]+[(x|N,i) for (x,i) in S]
        assert valid(colp,n+1,SA)==[] 
        colpp=double(colp,n+1,SA)
        SAA=[(x,i) for (x,i) in SA]+[(x|(2*N),i) for (x,i) in RA]
        b=valid(colpp,n+2,SAA)
        print('level',n+1,': propagated S\'=S^0 u R^1 valid for next double?', b==[], 'bad', len(b), b[:5], flush=True)
        if b: break
        col,colp,S,R,n=colp,colpp,SA,RA,n+1
