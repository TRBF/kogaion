import numpy as np
from itertools import product
rng=np.random.default_rng(1)
worst={k:np.inf for k in 'S d_pos d_neg ratio_pos ratio_neg'.split()}
def rnd(n):
    A=(rng.random((n,n))<rng.uniform(.1,.9)).astype(float);np.fill_diagonal(A,0);A[0]=0;A[1,0]=1
    d=10**rng.uniform(-2,1);e=rng.uniform(.01,.99)   # deliberately also OUTSIDE legal range (eps<1 only)
    W=np.where(A>0,-1+e,-1-d);np.fill_diagonal(W,0);return W,d,e
for t in range(300000):
    n=int(rng.integers(2,8));W,d,e=rnd(n);x=rng.random(n)*10**rng.uniform(-3,.3,n)
    y=W@x+1;v=-x+np.maximum(y,0);S=x.sum()
    worst['S']=min(worst['S'],v.sum()-(n*(1-(1+d)*S)+d*S))
    xj,xk=x[0],x[1];D=v[1]-v[0]
    lr=v[0]/xj-v[1]/xk;r=xj/xk
    if y[0]>0:
        worst['d_pos']=min(worst['d_pos'],D-(d*xk+e*xj))
        worst['ratio_pos']=min(worst['ratio_pos'],(y[0]/xj*(1-r)-(1+d)+(1-e)*r-lr)/(1+abs(lr)))
    else:
        worst['d_neg']=min(worst['d_neg'],D+(xk-xj)); worst['ratio_neg']=min(worst['ratio_neg'],-lr)
print("min slack (should be >= -1e-9):",worst)
# exhaustive digraphs n<=4 with node 0 source, edge 0->1
h=.02;tot=bad=0
for n in (2,3,4):
    pos=[(i,j) for i in range(1,n) for j in range(n) if i!=j and (i,j)!=(1,0)]
    G=list(product([0,1],repeat=len(pos)))
    if not G: G=[()]
    for (d,e) in [(.5,.25),(.1,.05),(2,.6),(.5,.02)]:
        A=np.zeros((len(G),n,n));A[:,1,0]=1
        for c,(i,j) in enumerate(pos): A[:,i,j]=[g[c] for g in G]
        W=np.where(A>0,-1+e,-1-d);W[:,range(n),range(n)]=0
        for s in range(3):
            x=rng.random((len(G),n));x[:,0]*=3
            f=lambda x:-x+np.maximum(np.einsum('gij,gj->gi',W,x)+1,0)
            for _ in range(15000): x=x+h*f(x+h/2*f(x))
            tot+=len(G);bad+=(x[:,0]>1e-3).sum()
print("exhaustive n<=4 runs",tot,"not dead at T=300:",bad)
