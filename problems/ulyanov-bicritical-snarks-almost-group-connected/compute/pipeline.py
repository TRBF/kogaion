"""Main pipeline.  Usage:
  pipeline.py <input.g6> <output.jsonl> [workers] [--only-bicritical]
For each graph: properties (girth, cyc4, colourable, bicritical, critical, non-colourable pairs),
Bad(G) (level 1), and for both groups the exact list of non-admissible zero-sum b (level 2).
Output: one JSON object per line.  Resumable (skips graphs already in output).
"""
import json
import os
import sys
import time
from multiprocessing import Pool
import networkx as nx
from common import read_g6
from props import girth, colourable, cyclically_4_edge_connected, bicritical_info
from level1_mitm import compute_bad_mitm
from networkx.algorithms.isomorphism import GraphMatcher
from level2 import level2
from satcheck import admissible as sat_admissible


def process(args):
    g6, only_bicrit = args
    G = nx.from_graph6_bytes(g6.encode())
    G = nx.convert_node_labels_to_integers(G)
    n = G.number_of_nodes()
    t0 = time.time()
    rec = {'g6': g6, 'n': n}
    rec['cubic'] = all(d == 3 for _, d in G.degree())
    rec['girth'] = girth(G)
    rec['cyc4'] = cyclically_4_edge_connected(G)
    rec['colourable'] = colourable(G)
    bic, crit, pairs = bicritical_info(G)
    rec['bicritical'] = bic
    rec['critical'] = crit
    rec['noncol_pairs'] = pairs
    if only_bicrit and not bic:
        # non-bicritical: exhibit a support-2 non-admissible boundary (SAT-checked) per group
        rec['skipped'] = True
        u, v = pairs[0]
        for group in ('Z22', 'Z4'):
            b = {w: 0 for w in range(n)}
            b[u] = 1
            b[v] = 1 if group == 'Z22' else 3
            nonadm = sat_admissible(G, group, b) is None
            rec[group] = {'almost_connected': False if nonadm else None,
                          'witness_nonadmissible': [b[w] for w in range(n)] if nonadm else None,
                          'n_nonadmissible': None}
        rec['time'] = time.time() - t0
        return rec
    nb, bad, _ = compute_bad_mitm(G)
    assert nb == len(bad)
    rec['Bad'] = [sorted(T) for T in bad]
    # automorphism orbits of Bad sets (non-admissibility is Aut(G)-invariant)
    auts = list(GraphMatcher(G, G).isomorphisms_iter())
    rec['aut_order'] = len(auts)
    seen = set()
    reps = []
    for T in bad:
        if T in seen:
            continue
        orb = set(frozenset(a[v] for v in T) for a in auts)
        seen |= orb
        reps.append((T, len(orb)))
    rec['Bad_orbits'] = [[sorted(T), sz] for T, sz in reps]
    for group in ('Z22', 'Z4'):
        nonadm = []
        total = 0
        info = []
        err = None
        for T1, sz in reps:
            r = level2(G, group, T1)
            if 'error' in r:
                err = r['error']
                break
            info.append({k: r[k] for k in ('samples', 'rank', 'uncovered_dim', 'after_multi') if k in r})
            total += sz * len(r['nonadmissible'])
            for b in r['nonadmissible']:
                nonadm.append([b[v] for v in range(n)])
        rec[group] = {
            'error': err,
            'n_nonadmissible': None if err else total,
            'nonadmissible_orbit_reps_T1': nonadm,
            'almost_connected': None if err else (total == 1),
            'level2_info': info,
        }
    rec['time'] = time.time() - t0
    return rec


def main():
    inp, out = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 4
    only_bicrit = '--only-bicritical' in sys.argv
    done = set()
    if os.path.exists(out):
        with open(out) as fh:
            for line in fh:
                done.add(json.loads(line)['g6'])
    todo = [(g6, only_bicrit) for g6, _ in read_g6(inp) if g6 not in done]
    print(f'{len(todo)} graphs to do ({len(done)} done)', file=sys.stderr, flush=True)
    with Pool(workers, maxtasksperchild=20) as pool, open(out, 'a') as fh:
        for rec in pool.imap_unordered(process, todo):
            fh.write(json.dumps(rec) + '\n')
            fh.flush()
            z = rec.get('Z22', {})
            q = rec.get('Z4', {})
            print(rec['n'], rec['g6'][:20], 'bicrit', rec['bicritical'], 'Z22',
                  z.get('n_nonadmissible'), 'Z4', q.get('n_nonadmissible'), '%.1fs' % rec['time'],
                  file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
