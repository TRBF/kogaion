"""For every graph in the given results files that FAILS almost-connectivity, pick one nonzero
non-admissible b (smallest support) per group, re-check with the independent SAT encoding and
produce a DRAT proof (CaDiCaL) verified by drat-trim.  Writes certificates/<tag>.{cnf,drat}
(proofs are deleted after verification if larger than 2 MB, keeping CNF + b in the JSON index;
re-run this script to regenerate them) and certificates/index.jsonl.
Usage: make_certs.py results1.jsonl [results2.jsonl ...]
"""
import json
import zlib
import os
import sys
import networkx as nx
from satcheck import admissible, drat_certificate

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'certificates')
os.makedirs(OUT, exist_ok=True)


def main():
    idx = open(os.path.join(OUT, 'index.jsonl'), 'a')
    for path in sys.argv[1:]:
        for line in open(path):
            r = json.loads(line)
            if 'Z22' not in r:
                continue
            G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(r['g6'].encode()))
            n = G.number_of_nodes()
            for group in ('Z22', 'Z4'):
                d = r[group]
                if d.get('almost_connected') is not False:
                    continue
                L = d.get('nonadmissible_orbit_reps_T1') or d.get('nonadmissible') or [d['witness_nonadmissible']]
                L = [b for b in L if any(b)]
                L.sort(key=lambda b: sum(1 for x in b if x))
                b = L[0]
                bd = {v: b[v] for v in range(n)}
                assert admissible(G, group, bd) is None
                tag = f"n{n}_{zlib.crc32(r['g6'].encode()):08x}_{group}"
                st = drat_certificate(G, group, bd, OUT, tag)
                proof = os.path.join(OUT, tag + '.drat')
                size = os.path.getsize(proof) if os.path.exists(proof) else 0
                if size > 2 * 1024 * 1024:
                    os.remove(proof)
                rec = {'g6': r['g6'], 'n': n, 'group': group, 'b': b, 'support': [v for v in range(n) if b[v]],
                       'status': st, 'cnf': tag + '.cnf', 'drat_kept': size <= 2 * 1024 * 1024,
                       'drat_bytes': size,
                       'orientation': 'edge (u,v) with u<v oriented u->v; boundary = out - in'}
                idx.write(json.dumps(rec) + '\n')
                idx.flush()
                print(n, group, st, rec['support'], size, flush=True)


if __name__ == '__main__':
    main()
