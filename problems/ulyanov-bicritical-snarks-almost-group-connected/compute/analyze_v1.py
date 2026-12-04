"""Pattern analysis on results_v1 (full lists of non-admissible b, n <= 24)."""
import json, glob, collections
import networkx as nx
for f in sorted(glob.glob('results_v1/snarks_*.jsonl'), key=lambda s: int(s.split('_')[-1].split('.')[0])):
    for line in open(f):
        r = json.loads(line)
        G = nx.from_graph6_bytes(r['g6'].encode())
        pairs = set(frozenset(p) for p in r['noncol_pairs'])
        bad2 = set(frozenset(T) for T in r['Bad'] if len(T) == 2)
        out = [r['n'], 'bicrit', r['bicritical'], 'crit', r['critical'], '#noncolpairs', len(pairs),
               'Badsizes', dict(collections.Counter(len(T) for T in r['Bad'])),
               'Bad2==noncolpairs', bad2 == pairs]
        for g in ('Z22', 'Z4'):
            L = r[g]['nonadmissible']
            supp = collections.Counter(sum(1 for x in b if x) for b in L)
            # support-2 non-admissible b's and their pairs
            s2 = set(frozenset(i for i, x in enumerate(b) if x) for b in L if sum(1 for x in b if x) == 2)
            # union of supports of nonadmissible
            out += [g, len(L), 'supp', dict(sorted(supp.items())), 'supp2pairs==noncol', s2 == pairs]
        print(*out)
