from math import comb
def maxcells(n,m,P):
    # exact integer max of sum d_j, 0<=d_j<=n, over m columns with sum C(d_j,2) <= P
    NEG=-10**9
    best=[0]+[NEG]*P   # best[p] = max cells using exactly pair budget p, after processing columns
    best=[0]*(P+1)     # allow slack: best[p]= max cells with pairs <= p
    for _ in range(m):
        nb=[NEG]*(P+1)
        for p in range(P+1):
            for d in range(n+1):
                c=comb(d,2)
                if c>p: break
                v=best[p-c]+d
                if v>nb[p]: nb[p]=v
        best=nb
    return best[P]
def mincolpairs(n,c=5):
    q,r=divmod(n,c); return r*comb(q+1,2)+(c-r)*comb(q,2)
for n,m in [(12,37),(13,36),(12,36),(11,38),(11,39),(11,40),(13,35)]:
    z=maxcells(n,m,comb(n,2))
    print(f'{n}x{m}: per-colour max cells (row-pair bound) {z}, 5*z={5*z}, need {n*m}, excluded_by_A={5*z<n*m}; '
          f'joint pair count m*mu={m*mincolpairs(n)} vs 5*C(n,2)={5*comb(n,2)} excluded_by_B={m*mincolpairs(n)>5*comb(n,2)}')
