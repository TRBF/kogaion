"""Random sample of bicritical snarks from a (possibly gzipped) HoG list: verify snark +
bicriticality, compute Bad(G) exactly (level1_mitm), and run level 2 for every Bad set
(both groups).  By the Corollary in report.md, Bad(G) = {emptyset} already implies almost-
Z2^2- and almost-Z4-connectivity; level 2 is run anyway as a direct check.
Usage: sample_large.py list.g6[.gz] out.jsonl K seed [workers]
"""
import gzip
import json
import random
import sys
import time
from multiprocessing import Pool
import networkx as nx
from props import colourable, cyclically_4_edge_connected, girth, bicritical_info
from level1_mitm import compute_bad_mitm
from level2 import level2


def work(g6):
    t = time.time()
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
    n = G.number_of_nodes()
    rec = {'g6': g6, 'n': n, 'girth': girth(G), 'cyc4': cyclically_4_edge_connected(G),
           'colourable': colourable(G)}
    bic, crit, pairs = bicritical_info(G)
    rec['bicritical'] = bic
    nb, bad, _ = compute_bad_mitm(G)
    rec['Bad'] = [sorted(T) for T in bad]
    for group in ('Z22', 'Z4'):
        tot = 0
        for T in bad:
            r = level2(G, group, T)
            if 'error' in r:
                tot = None
                break
            tot += len(r['nonadmissible'])
        rec[group] = {'n_nonadmissible_over_Bad': tot, 'almost_connected': tot == 1 if tot is not None else None}
    rec['time'] = time.time() - t
    return rec


def main():
    path, out, K, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as fh:
        lines = [l.strip() for l in fh if l.strip()]
    rng = random.Random(seed)
    sample = rng.sample(lines, K)
    with Pool(workers) as pool, open(out, 'a') as fo:
        for rec in pool.imap_unordered(work, sample):
            fo.write(json.dumps(rec) + '\n')
            fo.flush()
            print(rec['n'], rec['bicritical'], 'Bad', rec['Bad'], rec['Z22'], rec['Z4'], '%.0fs' % rec['time'],
                  file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
