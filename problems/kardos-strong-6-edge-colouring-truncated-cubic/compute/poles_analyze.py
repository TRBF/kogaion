"""Analyse 2-pole state sets (from tpole) and test gluing compatibility across 2-edge-cuts.
State (a,A,b,B): a = colour of cut edge at pole u (= unique colour missing from u's 5-clique), A = colours of u's two port-triangle edges;
same at v. Gluing P1 (u1,v1) and P2 (u2,v2) by edges u1u2, v1v2: need a1=a2, b1=b2, A1∩A2=∅, B1∩B2=∅."""
import sys, itertools, collections, glob
pairs_by_b = {}
for b in range(6):
    rest = [c for c in range(6)]
    pairs_by_b[b] = [(x, y) for x in range(6) for y in range(x+1, 6) if x != b and y != b]
PERMS = list(itertools.permutations(range(6)))
def expand(mask):
    base = []
    for b in range(6):
        for r, (x, y) in enumerate(pairs_by_b[b]):
            if mask[b*10+r] == '1': base.append((0, frozenset((1, 2)), b, frozenset((x, y))))
    S = set()
    for p in PERMS:
        for (a, A, b, B) in base:
            S.add((p[a], frozenset(p[i] for i in A), p[b], frozenset(p[i] for i in B)))
    return frozenset(S)
def swap(S):
    return frozenset((b, B, a, A) for (a, A, b, B) in S)
def compatible(S1, S2):
    idx = collections.defaultdict(list)
    for (a, A, b, B) in S2: idx[(a, b)].append((A, B))
    for (a, A, b, B) in S1:
        for (A2, B2) in idx[(a, b)]:
            if not (A & A2) and not (B & B2): return True
    return False
if __name__ == '__main__':
    files = sys.argv[1:]
    masks = collections.defaultdict(list)   # mask -> list of (m, g6, u, v)
    for f in files:
        m = int(f.split('/m')[-1].split('.')[0])
        for line in open(f):
            g6, u, v, mask = line.split()
            masks[mask].append((m, g6, int(u), int(v)))
    print("distinct masks:", len(masks))
    sets = {}
    for mk in masks:
        sets[mk] = expand(mk)
    full = 6*10*6  # total states without normalization: a(6) * A(10) * b(6) * B(10) = 3600
    print("state-set sizes (out of 3600):")
    sz = collections.Counter()
    for mk, L in masks.items():
        for (m, g, u, v) in L: sz[(m, len(sets[mk]))] += 1
    for k in sorted(sz): print("  m=%d |S|=%d : %d poles" % (k[0], k[1], sz[k]))
    # empty sets?
    for mk, L in masks.items():
        if '1' not in mk: print("EMPTY state set (2-pole itself uncolourable!):", L[:5])
    # pairwise compatibility of distinct state sets (both orientations)
    keys = list(sets)
    minm = {mk: min(x[0] for x in masks[mk]) for mk in keys}
    bad = []
    for i, k1 in enumerate(keys):
        for k2 in keys[i:]:
            S1, S2 = sets[k1], sets[k2]
            if not compatible(S1, S2) or not compatible(S1, swap(S2)):
                bad.append((minm[k1] + minm[k2], k1, k2))
    bad.sort()
    print("incompatible (mask1, mask2) pairs:", len(bad))
    for t in bad[:20]:
        print("  n=%d" % t[0], masks[t[1]][0], masks[t[2]][0])
