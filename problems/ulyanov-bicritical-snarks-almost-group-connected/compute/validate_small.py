"""Cross-validation on small snarks:
  (1) level-1 Bad (bitmap cover + NFA) vs exact DFA (stage1.compute_bad)       [n <= 22]
  (2) per T1 in Bad: level-2 non-admissible set vs restricted transfer automaton
      (automaton.nonadmissible with allowed letters)                           [n <= 22]
  (3) Petersen: full unrestricted automaton count and numpy brute force over all 3^15 f.
  (4) random zero-sum b: SAT verdict vs pipeline verdict (non-admissible iff in list).
Usage: validate_small.py file.g6 [max_graphs]
"""
import sys
import time
import random
import itertools
import numpy as np
import networkx as nx
from common import read_g6
from stage1 import compute_bad
from level1 import compute_bad_cover
from level2 import level2
from automaton import nonadmissible
from satcheck import admissible


def brute_force(G, group):
    """All 3^m nowhere-zero f; return set of boundaries (as tuples)."""
    n, edges = G.number_of_nodes(), sorted((min(e), max(e)) for e in G.edges())
    m = len(edges)
    vals = np.array(list(itertools.product((1, 2, 3), repeat=m)), dtype=np.int8)
    bd = np.zeros((vals.shape[0], n), dtype=np.int8)
    for j, (u, v) in enumerate(edges):
        if group == 'Z22':
            bd[:, u] ^= vals[:, j]
            bd[:, v] ^= vals[:, j]
        else:
            bd[:, u] = (bd[:, u] + vals[:, j]) % 4
            bd[:, v] = (bd[:, v] - vals[:, j]) % 4
    codes = (bd.astype(np.int64) * (4 ** np.arange(n))).sum(axis=1)
    return set(np.unique(codes).tolist())


def main():
    path = sys.argv[1]
    maxg = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
    rng = random.Random(7)
    for g6, G in read_g6(path)[:maxg]:
        G = nx.convert_node_labels_to_integers(G)
        n = G.number_of_nodes()
        t = time.time()
        nb_exact, bad_exact, _ = compute_bad(G)
        bad_cov, _, _ = compute_bad_cover(G)
        same1 = set(bad_exact) == set(bad_cov)
        line = [g6, 'n', n, 'Bad', len(bad_cov), 'level1_match', same1]
        for group in ('Z22', 'Z4'):
            nonadm = []
            agree = True
            for T1 in bad_cov:
                r = level2(G, group, T1)
                assert 'error' not in r, r
                L2 = r['nonadmissible']
                allowed = {v: ((1, 3) if v in T1 else (0, 2)) for v in G.nodes()}
                cnt, ex, _, _ = nonadmissible(G, group, allowed=allowed, max_examples=50)
                if cnt != len(L2):
                    agree = False
                nonadm.extend(L2)
            line += [group, 'nonadm', len(nonadm), 'L2_vs_automaton', agree]
            if n == 10:
                cnt_full, _, _, _ = nonadmissible(G, group)
                img = brute_force(G, group)
                zs = 0
                for code in range(4 ** n):
                    pass
                # number of zero-sum b = 4^(n-1); non-admissible = 4^(n-1) - |image|
                line += ['full_automaton', cnt_full, 'bruteforce', 4 ** (n - 1) - len(img)]
            # random b sample vs SAT
            nonset = set(tuple(b[v] for v in range(n)) for b in nonadm)
            mism = 0
            for _ in range(200):
                b = [rng.randrange(4) for _ in range(n - 1)]
                s = 0
                for x in b:
                    s = (s ^ x) if group == 'Z22' else (s + x) % 4
                b.append(s if group == 'Z22' else (-s) % 4)
                bd = {v: b[v] for v in range(n)}
                sat = admissible(G, group, bd) is not None
                if sat == (tuple(b) in nonset):
                    mism += 1
            for b in nonadm:
                if admissible(G, group, b) is not None:
                    mism += 1
            line += ['sat_mismatches', mism]
        line += ['time %.1f' % (time.time() - t)]
        print(*line, flush=True)


if __name__ == '__main__':
    main()
