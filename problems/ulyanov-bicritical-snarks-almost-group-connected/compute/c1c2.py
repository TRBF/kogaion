"""Test solver B's statements (attempts/solver_B_algebraic.md, Thm 7) by methods independent
of the exhaustive pipeline:
 (C1) every nonempty even T is odd(H) for a connected spanning H.
      -> per-T exact NFA (stage1.is_good; not the meet-in-the-middle code).
 (C2) every nonempty even S: vertex-disjoint cycles covering V-S (cycles may pass through S),
      each cycle with an even number of vertices outside S.
      -> SAT: by Thm 1 (T = empty) (C2)(S) <=> b = 2*1_S (Z2^2 value (0,1) on S) admissible.
         The SAT model f is decoded to H = {e : f(e) in {1,3}} and H is checked DIRECTLY
         against the (C2) wording (degrees 0/2, all of V-S covered, parity per cycle).
         A SAT-UNSAT S is a (C2) counterexample (C2 holds iff admissible, Thm 1).
Samples per graph: all |S|=2 and |T|=2, all |S|,|T|=4 if C(n,4) <= LIM4 else random LIM4,
random R sets of size 6, random R arbitrary even sets.
Usage: c1c2.py results.jsonl out.jsonl [bicritical|nonbicritical|all] [max_graphs] [workers]
"""
import itertools
import json
import random
import sys
import zlib
from math import comb
from multiprocessing import Pool
import networkx as nx
from satcheck import admissible
from stage1 import make_step_fn, is_good
from common import good_order

LIM4 = 3000
R = 300


def c2_witness_ok(G, S, f):
    H = [e for e, a in f.items() if a in (1, 3)]
    HG = nx.Graph()
    HG.add_nodes_from(G.nodes())
    HG.add_edges_from(H)
    for v in G.nodes():
        d = HG.degree(v)
        if d not in (0, 2):
            return False
        if v not in S and d != 2:
            return False
    for comp in nx.connected_components(HG):
        if len(comp) == 1:
            continue
        if sum(1 for v in comp if v not in S) % 2:
            return False
    return True


def sets(n, rng):
    out = [frozenset(p) for p in itertools.combinations(range(n), 2)]
    if comb(n, 4) <= LIM4:
        out += [frozenset(p) for p in itertools.combinations(range(n), 4)]
    else:
        out += [frozenset(rng.sample(range(n), 4)) for _ in range(LIM4)]
    out += [frozenset(rng.sample(range(n), 6)) for _ in range(R)]
    for _ in range(R):
        s = [v for v in range(n) if rng.random() < 0.5]
        if len(s) % 2:
            s = s[:-1]
        if s:
            out.append(frozenset(s))
    return list(dict.fromkeys(out))


def work(args):
    g6, = args
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
    n = G.number_of_nodes()
    rng = random.Random(zlib.crc32(g6.encode()))
    order, _ = good_order(G)
    steps = make_step_fn(G, order)
    cache = {}
    c1_fail, c2_fail, c2_badwit = [], [], 0
    L = sets(n, rng)
    for S in L:
        if not is_good(steps, order, S, cache):
            c1_fail.append(sorted(S))
        b = {v: (2 if v in S else 0) for v in range(n)}
        f = admissible(G, 'Z22', b)
        if f is None:
            c2_fail.append(sorted(S))
        elif not c2_witness_ok(G, S, f):
            c2_badwit += 1
    return {'g6': g6, 'n': n, 'tested_sets': len(L), 'C1_fail': c1_fail, 'C2_fail': c2_fail,
            'C2_witness_check_errors': c2_badwit}


def main():
    inp, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'bicritical'
    maxg = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    todo = []
    for line in open(inp):
        r = json.loads(line)
        if mode == 'all' or (mode == 'bicritical') == r['bicritical']:
            todo.append((r['g6'],))
    todo = todo[:maxg]
    with Pool(workers) as pool, open(out, 'w') as fo:
        for res in pool.imap_unordered(work, todo):
            fo.write(json.dumps(res) + '\n')
            fo.flush()
            print(res['n'], res['tested_sets'], 'C1fail', len(res['C1_fail']), 'C2fail', len(res['C2_fail']),
                  'witerr', res['C2_witness_check_errors'], file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
