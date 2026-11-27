"""Negative control: random (not optimised) quotient colourings; the full-lift count and the
quotient-criterion count of disconnected triples must agree exactly."""
import random, subprocess, io, contextlib
import numpy as np
import verify_lift, verify_quotient
rng=random.Random(3)
def rand_cert(k,n,fn):
    g=[(a<<1)|1 for a in range(n)]; V=1<<k
    col=[[j for j in range(n)] for t in range(V)]
    at=[[j for j in range(n)] for t in range(V)]
    for _ in range(300):
        t=rng.randrange(V); c1,c2=rng.sample(range(n),2)
        x=t;c=c1;path=[]
        while True:
            j=at[x][c]; path.append((x,j)); x^=g[j]; c=c2 if c==c1 else c1
            if x==t and c==c1: break
        for (x0,j) in path:
            nw=c2 if col[x0][j]==c1 else c1; col[x0][j]=nw; col[x0^g[j]][j]=nw
        for (x0,j) in path:
            at[x0][col[x0][j]]=j; at[x0^g[j]][col[x0^g[j]][j]]=j
    with open(fn,'w') as f:
        f.write(f"k {k} n {n}\ngens "+' '.join(map(str,g))+'\n')
        for r in col: f.write(' '.join(map(str,r))+'\n')
for i in range(4):
    fn=f'/tmp/neg{i}.txt'; rand_cert(4,8,fn)
    a=io.StringIO(); b=io.StringIO()
    with contextlib.redirect_stdout(a): verify_lift.main(fn)
    with contextlib.redirect_stdout(b): verify_quotient.main(fn)
    print(a.getvalue().strip().split(';')[-1], '|', b.getvalue().strip().split(';')[-1])
