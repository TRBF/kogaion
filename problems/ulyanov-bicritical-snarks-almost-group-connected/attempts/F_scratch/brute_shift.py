"""Brute-force check of Lemma S consequences on small cubic graphs (all f in {1,2,3}^E):
 (a) |T|<=2: Z4 b = t+2beta admissible  <=>  Z2^2 (1_T, beta+1_u) admissible  (u in T; T=∅: (0,beta)).
 (b) general T: Lemma S bijection when a shift set R exists (R computed from all H with odd(H)=T).
Usage: python brute_shift.py g6 [g6 ...]
"""
import sys, itertools
import numpy as np
import networkx as nx
sys.path.insert(0, '/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/attempts/F_scratch')
from perT import partitions_for_T, coarser
from perT_R import solvable

def realised(G, E, group):
    n = G.number_of_nodes(); m = len(E)
    seen = set()
    k = min(m, 10)
    tail = np.array(list(itertools.product([1, 2, 3], repeat=k)), dtype=np.int64)
    for pre in itertools.product([1, 2, 3], repeat=m - k):
        vals = np.concatenate([np.tile(np.array(pre, dtype=np.int64), (len(tail), 1)), tail], axis=1)
        B = np.zeros((len(vals), n), dtype=np.int64)
        for i, (u, v) in enumerate(E):
            if group == 'Z4':
                B[:, u] += vals[:, i]; B[:, v] -= vals[:, i]
            else:
                B[:, u] ^= vals[:, i]; B[:, v] ^= vals[:, i]
        if group == 'Z4': B %= 4
        code = np.zeros(len(vals), dtype=np.int64)
        for v in range(n):
            code = code * 4 + B[:, v]
        seen.update(np.unique(code).tolist())
    return seen

def enc(n, t, beta):
    c = 0
    for v in range(n):
        c = c * 4 + ((t >> v) & 1) + 2 * ((beta >> v) & 1)
    return c

def main():
    for g6 in sys.argv[1:]:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        n = G.number_of_nodes(); E = list(G.edges())
        R4 = realised(G, E, 'Z4'); R2 = realised(G, E, 'Z22')
        bad = 0; checked = 0; withR = 0
        for T in range(1 << n):
            if bin(T).count('1') % 2: continue
            tsz = bin(T).count('1')
            parts = list(partitions_for_T(G, E, {v for v in range(n) if T >> v & 1}))
            maxi = [p for p in parts if not any(q != p and coarser(q, p) for q in parts)]
            rows = [(K, (bin(K & T).count('1') // 2) & 1) for p in maxi for K in p]
            # find R explicitly by brute force (n small)
            Rset = None
            if tsz <= 2:
                Rset = (T & -T) if T else 0
            else:
                for R in range(1 << n):
                    if all(bin(K & R).count('1') % 2 == r for K, r in rows):
                        Rset = R; break
            if Rset is None: continue
            withR += 1
            for beta in range(1 << n):
                if ((tsz + 2 * bin(beta).count('1')) % 4) != 0: continue
                checked += 1
                a4 = enc(n, T, beta) in R4
                a2 = enc(n, T, beta ^ Rset) in R2
                if a4 != a2: bad += 1
        print(g6, 'n', n, 'T with shift set', withR, 'boundaries checked', checked, 'mismatches', bad, flush=True)

if __name__ == '__main__':
    main()
