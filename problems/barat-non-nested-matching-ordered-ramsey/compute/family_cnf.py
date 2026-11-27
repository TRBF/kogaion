"""CNF with clauses for a SUBFAMILY of non-nested n-matchings (Dyck-word types filtered), both colours,
plus unit 'edge (1,m) red'. A subfamily is a subset of the full formula's clauses, so UNSAT of it implies UNSAT of full.
usage: python family_cnf.py n m family outfile
families: full | blocks (concatenation of all-crossing blocks) | maxgap<g> (consecutive used points differ by <= g)"""
import sys, itertools
n, m, fam, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
def var(i, j): return (i-1)*m - (i-1)*i//2 + (j-i)
def dyck(n):
    res = []
    def rec(w, o, c):
        if o == n and c == n: res.append(w); return
        if o < n: rec(w+'(', o+1, c)
        if c < o: rec(w+')', o, c+1)
    rec('', 0, 0); return res
def is_blocks(w):
    # split into primitive pieces; each must be '('*k + ')'*k
    d = 0; st = 0
    for k, ch in enumerate(w):
        d += 1 if ch == '(' else -1
        if d == 0:
            p = w[st:k+1]; h = len(p)//2
            if p != '('*h + ')'*h: return False
            st = k+1
    return True
D = dyck(n)
if fam == 'blocks': D = [w for w in D if is_blocks(w)]
gap = int(fam[6:]) if fam.startswith('maxgap') else None
pairings = []
for w in D:
    L = [k for k, ch in enumerate(w) if ch == '(']; R = [k for k, ch in enumerate(w) if ch == ')']
    pairings.append(list(zip(L, R)))
lines = 0
with open(out, 'w') as f:
    f.write('%d 0\n' % -var(1, m)); lines += 1
    for S in itertools.combinations(range(1, m+1), 2*n):
        if gap is not None and any(S[k+1]-S[k] > gap for k in range(2*n-1)): continue
        for P in pairings:
            vs = [var(S[a], S[b]) for a, b in P]
            f.write(' '.join(map(str, vs)) + ' 0\n')
            f.write(' '.join(str(-v) for v in vs) + ' 0\n')
            lines += 2
import os
body = open(out).read()
with open(out, 'w') as f:
    f.write('p cnf %d %d\n' % (m*(m-1)//2, lines)); f.write(body)
print(fam, 'types', len(D), 'clauses', lines)
