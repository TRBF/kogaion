"""Write the FULL CNF (all non-nested n-matchings, both colours) for K_m, independent of CEGAR.
Enumerates 2n-subsets and Dyck words (lefts/rights interleaving); k-th left pairs with k-th right.
usage: python full_cnf.py n m outfile   (+ unit clause: edge (1,m) red)"""
import sys, itertools
n, m, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
def var(i, j):  # i<j, lex order numbering from 1
    return (i-1)*m - (i-1)*i//2 + (j-i)
def dyck(n):
    res = []
    def rec(w, o, c):
        if o == n and c == n: res.append(w); return
        if o < n: rec(w+'(', o+1, c)
        if c < o: rec(w+')', o, c+1)
    rec('', 0, 0); return res
D = dyck(n)
pairings = []
for w in D:
    L = [k for k, ch in enumerate(w) if ch == '(']; R = [k for k, ch in enumerate(w) if ch == ')']
    pairings.append(list(zip(L, R)))
nc = 0
with open(out, 'w') as f:
    f.write('p cnf %d %d\n' % (m*(m-1)//2, 2*len(D)*len(list(itertools.combinations(range(m), 2*n)))+1))
    f.write('%d 0\n' % -var(1, m))
    for S in itertools.combinations(range(1, m+1), 2*n):
        for P in pairings:
            vs = [var(S[a], S[b]) for a, b in P]
            f.write(' '.join(map(str, vs)) + ' 0\n')
            f.write(' '.join(str(-v) for v in vs) + ' 0\n')
            nc += 2
print('clauses', nc+1)
