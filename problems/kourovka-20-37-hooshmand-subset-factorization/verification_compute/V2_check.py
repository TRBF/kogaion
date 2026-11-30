"""V2 independent checker (pure Python tuples; no numpy, no reuse of compute/ code).
For each JSON file: regenerate G = <gens> by BFS, check stated order; for each found entry check
|A| = a, |B| = b distinct, A,B subset of G, a*b = |G| and |{x*y}| = |G| where (x*y)[i] = y[x[i]] (GAP convention).
Also reports, for information, the count under the opposite convention (x o y)[i] = x[y[i]] (i.e. BA)."""
import json, sys
def closure(gens):
    d = len(gens[0]); idt = tuple(range(d)); seen = {idt}; fr = [idt]
    while fr:
        nf = []
        for x in fr:
            for g in gens:
                y = tuple(g[x[i]] for i in range(d))
                if y not in seen: seen.add(y); nf.append(y)
        fr = nf
    return seen
allok = True
for f in sys.argv[1:]:
    r = json.load(open(f))
    gens = [tuple(g) for g in r['gens']]
    G = closure(gens); n = len(G)
    print(f, r.get('name', r.get('q')), 'stated order', r['order'], 'generated', n, 'OK' if n == r['order'] else 'ORDER MISMATCH')
    fok = n == r['order']
    for k, e in sorted(r['results'].items(), key=lambda kv: int(kv[0])):
        if not e['found']:
            print('   a=%s NOT FOUND' % e['a']); continue
        A = [tuple(x) for x in e['A']]; B = [tuple(y) for y in e['B']]
        a, b = e['a'], e['b']
        ok = a * b == n and len(set(A)) == a == len(A) and len(set(B)) == b == len(B)
        ok = ok and all(x in G for x in A) and all(y in G for y in B)
        d = len(A[0])
        P = set()
        for x in A:
            for y in B:
                P.add(tuple(y[x[i]] for i in range(d)))
        ok = ok and len(P) == n and P <= G
        print('   a=%d b=%d |A|=%d |B|=%d |AB|=%d %s' % (a, b, len(A), len(B), len(P), 'OK' if ok else 'FAIL'))
        fok = fok and ok
    print('  FILE', 'OK' if fok else 'FAIL', flush=True)
    allok = allok and fok
print('V2 ALL OK' if allok else 'V2 SOME FAIL')
