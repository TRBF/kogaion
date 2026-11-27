# Generate full CNF: for every non-nested n-matching on [m] (by DEFINITION: all 2n-subsets x all perfect
# matchings, filtered pairwise by the nesting definition), two clauses: not-all-red (positive), not-all-blue (negative).
# var(i,j) lexicographic, TRUE = blue. Optional unit "-var(1,m)" (edge (1,m) red; WLOG by colour swap).
import sys, itertools
from math import comb
def perfect_matchings(pts):
    if not pts: yield []; return
    a = pts[0]
    for k in range(1, len(pts)):
        rest = pts[1:k] + pts[k+1:]
        for pm in perfect_matchings(rest): yield [(a, pts[k])] + pm
def main(n, m, out, unit, mode):
    V = {}; c = 1
    for i in range(1, m+1):
        for j in range(i+1, m+1): V[(i, j)] = c; c += 1
    cls = []
    if mode == 'brute':
        for S in itertools.combinations(range(1, m+1), 2*n):
            for pm in perfect_matchings(list(S)):
                if any((i < s < t < j) for (i, j) in pm for (s, t) in pm): continue
                cls.append([V[e] for e in pm])
    else:  # dyck: k-th left paired with k-th right; still re-checked by definition
        for S in itertools.combinations(range(1, m+1), 2*n):
            for L in itertools.combinations(range(2*n), n):
                if L[0] != 0: continue
                Ls = set(L); R = [x for x in range(2*n) if x not in Ls]
                if any(R[k] < L[k] for k in range(n)): continue
                pm = [(S[L[k]], S[R[k]]) for k in range(n)]
                assert not any((i < s < t < j) for (i, j) in pm for (s, t) in pm)
                cls.append([V[e] for e in pm])
    cat = comb(2*n, n) // (n+1)
    print(n, m, mode, 'NN matchings:', len(cls), 'expected C(m,2n)*Cat(n) =', comb(m, 2*n)*cat, file=sys.stderr)
    with open(out, 'w') as f:
        f.write(f'p cnf {len(V)} {2*len(cls) + (1 if unit else 0)}\n')
        if unit: f.write(f'-{V[(1, m)]} 0\n')
        for cl in cls:
            f.write(' '.join(map(str, cl)) + ' 0\n')
            f.write(' '.join(str(-x) for x in cl) + ' 0\n')
if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4] == '1', sys.argv[5])
