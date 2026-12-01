import numpy as np
from scipy.integrate import solve_ivp
rng=np.random.default_rng(12345)
def W_of(A,e,d):
    W=np.where(A>0,-1+e,-1-d); np.fill_diagonal(W,0); return W
def rhs(W,th):
    return lambda t,x: -x+np.maximum(W@x+th,0)
def rand_graph(n,p):
    A=(rng.random((n,n))<p).astype(int); np.fill_diagonal(A,0)
    A[:,0]=0          # A[i,l]=1 means l->i ; row = target. j=0 has no incoming: A[0,:]=0
    A[0,:]=0
    A[1,0]=1          # 0 -> 1
    return A
worst_max_xj=0; fails=[]; lyap_viol=0; checked=0
Tend=400
for trial in range(1500):
    n=int(rng.integers(2,9)); A=rand_graph(n,rng.uniform(.1,.9))
    d=10**rng.uniform(-1.5,1); 
    mode=trial%3
    e = rng.uniform(0.01,0.99)*d/(1+d) if mode==0 else (rng.uniform(.9,.999) if mode==1 else rng.uniform(.01,.99))
    th=10**rng.uniform(-1,1)
    x0=rng.random(n)*th*rng.uniform(0,3)
    if trial%4==0: x0[1]=0.0
    if trial%7==0: x0[0]=0.0; x0[1:]*=0.1
    W=W_of(A,e,d)
    sol=solve_ivp(rhs(W,th),(0,Tend),x0,rtol=1e-10,atol=1e-13,dense_output=True,method='LSODA')
    xT=sol.y[:,-1]
    if xT[0]>1e-6: fails.append((trial,n,d,e,th,xT[0]))
    # Lyapunov check along trajectory: compute eta,M,T per proof, check Phi' <= -min(alpha eta, c/2) wherever x_j>eta and r<=1+rho
    M=max(th,x0.max()); Sstar=th/(1+d-d/n); eta=0.5*(Sstar-th/(1+d))
    ts=np.linspace(0,Tend,40001); X=sol.sol(ts)
    S=X.sum(0); ok=S>=th/(1+d)+eta
    rho=(d+e)/2; c=min(rho,(1+d)*eta/M); alpha=c/(2*(1+d)*M)
    for idx in np.nonzero(ok)[0][::50]:
        x=X[:,idx]; xj,xk=x[0],x[1]
        if xj<=eta or xk<=0 or xj/xk>1+rho: continue
        y=W@x+th; v=-x+np.maximum(y,0)
        phid=v[0]/xj-v[1]/xk+alpha*v[0]
        checked+=1
        if phid> -min(alpha*eta,c/2)+1e-9: lyap_viol+=1
print("trials 1500, not dead (x_j(T)>1e-6) at T=%d:"%Tend,len(fails))
for f in fails[:10]: print(f)
print("Lyapunov points checked",checked,"violations",lyap_viol)
