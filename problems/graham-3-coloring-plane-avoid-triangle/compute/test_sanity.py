import numpy as np, time
from core import *
# right isosceles in Z^2, 2 colours (Shader: right triangles are 2-Ramsey)
for N in [3,4,5,6,8]:
    pts=np.array([x+1j*y for x in range(N) for y in range(N)])
    E=find_copies(pts,1j)
    print('Z2',N,len(pts),len(E),solve(len(pts),E,2,30)[0],'k=3:',solve(len(pts),E,3,30)[0])
# equilateral in Eisenstein lattice, 2 colours: should be SAT always
w=np.exp(1j*np.pi/3)
for N in [5,10]:
    pts=np.array([x+y*w for x in range(N) for y in range(N)])
    E=find_copies(pts,w)
    print('eq',N,len(E),solve(len(pts),E,2,30)[0])
# 30-60-90: 0,1, 1+ i sqrt3 (sides 1, sqrt3, 2) in Eisenstein lattice, 2 colours (EGMRSS: 2-Ramsey)
for N in [4,6,8,10]:
    pts=np.array([x+y*w for x in range(-N,N+1) for y in range(-N,N+1)])
    pts=pts[np.abs(pts)<=N]
    E=find_copies(pts,1+1j*np.sqrt(3))
    print('306090',N,len(pts),len(E),solve(len(pts),E,2,30)[0])
