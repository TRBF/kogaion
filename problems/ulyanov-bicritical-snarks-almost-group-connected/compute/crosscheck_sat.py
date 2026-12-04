"""Independent SAT cross-check of pipeline verdicts on almost-connected graphs.
For each graph marked almost-connected (both groups) in a results jsonl file, check by SAT
(satcheck.admissible, separate code path from level1/level2):
  * every b supported on <= 2 vertices (all values) except b = 0 is admissible,
  * b = 0 is NOT admissible,
  * R random zero-sum b are admissible, and every b supported on 3 vertices for a random
    sample of vertex triples.
Usage: crosscheck_sat.py results.jsonl out.jsonl [R] [workers]
"""
import itertools
import zlib
import json
import random
import sys
from multiprocessing import Pool
import networkx as nx
from satcheck import admissible, check_witness, gadd, gneg


def zero_sum_completions(group, vals):
    s = 0
    for x in vals:
        s = gadd(group, s, x)
    return gneg(group, s)


def check(args):
    g6, R, seed = args
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
    n = G.number_of_nodes()
    rng = random.Random(seed)
    out = {'g6': g6, 'n': n}
    for group in ('Z22', 'Z4'):
        fails = []
        tested = 0
        zero = {v: 0 for v in range(n)}
        zero_adm = admissible(G, group, zero) is not None
        # support <= 2
        for u, v in itertools.combinations(range(n), 2):
            for x in (1, 2, 3):
                b = dict(zero)
                b[u] = x
                b[v] = gneg(group, x)
                f = admissible(G, group, b)
                tested += 1
                if f is None:
                    fails.append([b[w] for w in range(n)])
                else:
                    assert check_witness(G, group, b, f)
        # random support-3
        for _ in range(R):
            u, v, w = rng.sample(range(n), 3)
            x, y = rng.randrange(1, 4), rng.randrange(1, 4)
            z = zero_sum_completions(group, [x, y])
            if z == 0:
                continue
            b = dict(zero)
            b[u], b[v], b[w] = x, y, z
            f = admissible(G, group, b)
            tested += 1
            if f is None:
                fails.append([b[t] for t in range(n)])
            else:
                assert check_witness(G, group, b, f)
        # random full
        for _ in range(R):
            vals = [rng.randrange(4) for _ in range(n - 1)]
            vals.append(zero_sum_completions(group, vals))
            if not any(vals):
                continue
            b = {t: vals[t] for t in range(n)}
            f = admissible(G, group, b)
            tested += 1
            if f is None:
                fails.append(vals)
            else:
                assert check_witness(G, group, b, f)
        out[group] = {'zero_admissible': zero_adm, 'tested_nonzero': tested, 'nonadmissible_found': fails}
    return out


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    todo = []
    for line in open(inp):
        r = json.loads(line)
        if r.get('Z22', {}).get('almost_connected') and r.get('Z4', {}).get('almost_connected'):
            todo.append((r['g6'], R, zlib.crc32(r["g6"].encode())))
    with Pool(workers) as pool, open(outp, 'w') as fh:
        for res in pool.imap_unordered(check, todo):
            fh.write(json.dumps(res) + '\n')
            fh.flush()
            print(res['n'], res['g6'][:20], *(f"{g}: zero_adm={res[g]['zero_admissible']} tested={res[g]['tested_nonzero']} "
                                             f"fails={len(res[g]['nonadmissible_found'])}" for g in ('Z22', 'Z4')),
                  file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
