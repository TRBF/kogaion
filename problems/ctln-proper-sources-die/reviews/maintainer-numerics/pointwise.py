# Pointwise adversarial check of Step 3/4 inequality: in region R = {x>=0, x_i<=M, S>=th/(1+d)+eta, x_j>eta, x_k>0, r<=1+rho}
# Phi' <= -min(alpha*eta, c/2)
import numpy as np
rng=np.random.default_rng(7)
viol=0;tot=0;worst=np.inf
for t in range(400000):
    n=int(rng.integers(2,8))
    A=(rng.random((n,n))<rng.uniform(0,1)).astype(int); np.fill_diagonal(A,0); A[0,:]=0; A[1,0]=1
    d=10**rng.uniform(-2,1.5); e=rng.uniform(1e-3,1-1e-6); th=10**rng.uniform(-1,1)
    W=np.where(A>0,-1+e,-1-d); np.fill_diagonal(W,0)
    M=th*10**rng.uniform(0,1); eta=rng.uniform(0,1)*M*rng.choice([1,1e-2,1e-4])
    rho=(d+e)/2
    x=rng.random(n)*M*rng.choice([1,.1],size=n)
    x[0]=rng.uniform(eta,M) if eta<M else M
    x[1]=x[0]/rng.uniform(1e-3,1+rho)
    if x[1]>M or x[0]<=eta: continue
    if x.sum()<th/(1+d)+eta: continue
    y=W@x+th; v=-x+np.maximum(y,0)
    c=min(rho,(1+d)*eta/M); alpha=c/(2*(1+d)*M)
    phid=v[0]/x[0]-v[1]/x[1]+alpha*v[0]
    slack=-min(alpha*eta,c/2)-phid
    tot+=1; worst=min(worst,slack/(1+abs(phid)))
    if slack< -1e-10: viol+=1
print("points",tot,"violations",viol,"min rel slack",worst)
