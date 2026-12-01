import numpy as np
from scipy.integrate import solve_ivp
def run(A,e,d,th,x0,T=2000):
    W=np.where(np.array(A)>0,-1+e,-1-d); np.fill_diagonal(W,0)
    s=solve_ivp(lambda t,x:-x+np.maximum(W@x+th,0),(0,T),x0,rtol=1e-11,atol=1e-14,method='LSODA',dense_output=True)
    ts=np.array([10,100,500,1000,T]); return s.sol(ts)[0]
# A[i][l]=1 iff l->i
n2=[[0,0],[1,0]]
for e,d in [(0.999,0.01),(0.5,0.01),(0.004,0.01),(0.9,5)]:
    print("n=2 j->k e,d",e,d, run(n2,e,d,1.0,[5.0,0.0]))
# j->k, k part of 3-cycle k->a->b->k, plus k->j? no (j source). eps near 1
A=np.zeros((4,4));A[1,0]=1;A[2,1]=1;A[3,2]=1;A[1,3]=1
for e,d in [(0.99,0.05),(0.2,0.5)]:
    print("3cycle e,d",e,d, run(A,e,d,1.0,[3.0,0,0,0]))
# j -> k where k is a source of the rest (k->a, k->b), x_j(0)=0
A=np.zeros((4,4));A[1,0]=1;A[2,1]=1;A[3,1]=1
print("chain/source",run(A,0.95,0.02,1.0,[0.0,0.0,0.3,0.3]))
