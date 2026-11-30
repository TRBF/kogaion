"""Independent verifier for dal.c certificate files (.txt.xz).
Different code path: graph6 decoded by networkx; neighbourhoods as python sets.
Checks every line:
  "<g6> T"            -> graph really has two vertices with equal open neighbourhoods
  "<g6> l1,..,ln ..." -> graph twin-free, labels a permutation of 1..n, open-nbhd sums pairwise distinct
  "<g6> COUNT c"      -> ignored (statistics line)
  "<g6> NONE"         -> reported as failure (would be a counterexample candidate)
Prints: file, #lines, #twin, #certified, #failures, #distinct g6, n set.
usage: python verify.py file1.txt.xz [file2 ...]   (files processed in parallel)
"""
import sys, lzma, networkx as nx
from multiprocessing import Pool

def check_file(fn):
    tw = cert = bad = 0; ns = set(); seen = set(); badlines = []
    with lzma.open(fn, 'rt') as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2 and parts[1] == 'COUNT':
                continue
            g6 = parts[0]
            G = nx.from_graph6_bytes(g6.encode())
            n = G.number_of_nodes(); ns.add(n)
            seen.add(g6)
            nb = [frozenset(G.neighbors(v)) for v in range(n)]
            has_twin = len(set(nb)) < n
            if parts[1] == 'T':
                if has_twin: tw += 1
                else: bad += 1; badlines.append(line)
                continue
            if parts[1] == 'NONE':
                bad += 1; badlines.append(line); continue
            lab = [int(x) for x in parts[1].split(',')]
            ok = (not has_twin) and sorted(lab) == list(range(1, n + 1))
            if ok:
                sums = [sum(lab[u] for u in nb[v]) for v in range(n)]
                ok = len(set(sums)) == n
            if ok: cert += 1
            else: bad += 1; badlines.append(line)
    return fn, tw + cert + bad, tw, cert, bad, len(seen), sorted(ns), badlines[:10]

if __name__ == '__main__':
    files = sys.argv[1:]
    tot = [0, 0, 0, 0, 0]
    with Pool(min(16, len(files))) as p:
        for r in p.imap_unordered(check_file, files):
            print(*r[:7], 'badlines:', r[7], flush=True)
            for i in range(5): tot[i] += r[1 + i]
    print('TOTAL lines %d twin %d certified %d FAIL %d distinct_g6(sum over files) %d' % tuple(tot))
