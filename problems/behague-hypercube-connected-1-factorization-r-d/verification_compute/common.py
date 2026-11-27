import numpy as np
def load_cert(path):
    toks=open(path).read().split()
    assert toks[0]=='m' and toks[2]=='d' and toks[4]=='A'
    m=int(toks[1]); d=int(toks[3])
    A=[int(t) for t in toks[5:5+d]]
    rest=[int(t) for t in toks[5+d:]]
    assert len(rest)==(1<<m)*d, (path,len(rest))
    tau=np.array(rest,dtype=np.int64).reshape(1<<m,d)
    return m,d,A,tau
def check_base(m,d,A,tau):
    """tau must be a proper d-colouring with consistent edge colours; returns list of problems"""
    probs=[]
    if len(set(A))!=d: probs.append('A not distinct')
    if 0 in A: probs.append('A contains 0')
    if any(a>>m for a in A): probs.append('A out of range')
    N=1<<m
    for y in range(N):
        if sorted(tau[y])!=list(range(d)): probs.append(f'row {y} not a permutation'); break
        for i in range(d):
            if tau[y,i]!=tau[y^A[i],i]: probs.append(f'edge ({y},{i}) inconsistent'); break
    return probs
def f2rank(vecs):
    basis={}  # leading bit -> vec
    r=0
    for v in vecs:
        while v:
            h=v.bit_length()-1
            if h in basis: v^=basis[h]
            else: basis[h]=v; r+=1; break
    return r
