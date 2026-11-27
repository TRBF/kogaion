"""Check the certificate thresholds are tight for the univariate relaxation: exhibit exact rational P
of degree <= D with P(0)=0, P(1)=1, 0<=P(j)<=1 on 0..d for (D,d)=(4,10),(9,47). LP via scipy, then
rationalise by interpolating through D+1 rationalised values and re-checking exactly."""
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction as Fr
from math import comb
def feas(D,d):
    # variables: values a_m in binomial basis P(j)=sum a_m C(j,m); maximise min slack
    nv=D+2  # a_0..a_D, delta
    A=[];b=[]
    for j in range(d+1):
        row=[comb(j,m) for m in range(D+1)]
        if j>=2:
            A.append(row+[1.0]); b.append(1.0)
            A.append([-v for v in row]+[1.0]); b.append(0.0)
    Aeq=[[comb(0,m) for m in range(D+1)]+[0],[comb(1,m) for m in range(D+1)]+[0]]
    res=linprog([0]*(D+1)+[-1],A_ub=A,b_ub=b,A_eq=Aeq,b_eq=[0,1],bounds=[(None,None)]*(D+1)+[(None,1)],method='highs')
    return res
for D,d in [(4,10),(9,47)]:
    res=feas(D,d); print(D,d,"LP max min-slack",res.x[-1])
    a=[Fr(x).limit_denominator(10**9) for x in res.x[:-1]]
    a[0]=Fr(0); a[1]=Fr(1)-a[0]  # P(1)=a0+a1
    vals=[sum(a[m]*comb(j,m) for m in range(D+1)) for j in range(d+1)]
    print("  exact check:",vals[0]==0,vals[1]==1,all(0<=v<=1 for v in vals), "min,max over 2..d:",float(min(vals[2:])),float(max(vals[2:])))
