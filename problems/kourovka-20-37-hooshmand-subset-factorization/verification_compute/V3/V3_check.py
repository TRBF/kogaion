"""V3 independent checker (own code, numpy). For each JSON: G = closure of gens (BFS), compare with stated order;
for each found entry: |A|=a, |B|=b (as sets, no repeats), a*b=|G|, A,B subsets of G, and #{x*y} = |G|
with GAP convention (x*y)[i] = y[x[i]]. Also reports the opposite convention count for information."""
import json, sys
import numpy as np
def closure(gens):
    d = len(gens[0]); e = tuple(range(d)); seen = {e}; fr = [e]
    G = [np.array(g) for g in gens]
    while fr:
        nf = []
        for x in fr:
            xa = np.array(x)
            for g in G:
                y = tuple(g[xa])          # x then g
                if y not in seen: seen.add(y); nf.append(y)
        fr = nf
    return seen
def key(M):  # rows -> bytes keys
    M = np.ascontiguousarray(M.astype(np.int16)); return {r.tobytes() for r in M}
allok = True
for f in sys.argv[1:]:
    r = json.load(open(f)); gens = r['gens']
    Gs = closure(gens); n = len(Gs)
    Gk = {np.array(g, dtype=np.int16).tobytes() for g in Gs}
    fok = (n == r['order'])
    print(f, r.get('name'), 'stated', r['order'], 'generated', n, 'OK' if fok else 'ORDER MISMATCH')
    for k_, e in sorted(r['results'].items(), key=lambda kv: int(kv[0])):
        if not e['found']: print('   a=%s NOT FOUND' % e['a']); continue
        A = np.array(e['A']); B = np.array(e['B']); a, b = e['a'], e['b']
        ok = a*b == n and len(key(A)) == a == len(A) and len(key(B)) == b == len(B)
        ok = ok and key(A) <= Gk and key(B) <= Gk
        P = set(); Q = set()
        for x in A:
            P |= key(B[:, x])            # rows y[x[i]] = x*y
        for x in A:
            Q |= key(x[B])               # x[y[i]] (opposite convention)
        ok = ok and len(P) == n
        print('   a=%d b=%d |AB|=%d (opp conv %d) %s' % (a, b, len(P), len(Q), 'OK' if ok else 'FAIL'))
        fok = fok and ok
    print('  FILE', 'OK' if fok else 'FAIL', flush=True); allok = allok and fok
print('V3 ALL OK' if allok else 'V3 SOME FAIL')
