# Independent checker (pure numpy, no GAP). GAP convention: (x*y)(i) = y[x[i]] (apply x first).
import json, sys, glob, numpy as np
def gen_group(gens, deg):
    idt = np.arange(deg,dtype=np.int16); seen = {idt.tobytes()}; frontier=[idt]
    G = [np.arange(deg)]
    gens = [np.array(g) for g in gens]
    while frontier:
        nf=[]
        for x in frontier:
            for g in gens:
                y = g[x]   # x then g
                t = y.tobytes()
                if t not in seen:
                    seen.add(t); nf.append(y)
        frontier = nf
    return seen
def check(f):
    r = json.load(open(f)); deg = r['degree']; n = r['order']
    gens = [np.array(g,dtype=np.int16) for g in r['gens']]
    for g in gens: assert sorted(g.tolist())==list(range(deg))
    Gs = gen_group(gens, deg)
    print(f, r['name'], 'stated', n, 'generated', len(Gs), 'OK' if len(Gs)==n else 'ORDER MISMATCH')
    allok = len(Gs)==n
    for k,e in r['results'].items():
        if not e['found']: print('  a',e['a'],'NOT FOUND'); continue
        A = np.array(e['A'],dtype=np.int16); B = np.array(e['B'],dtype=np.int16)
        a,b = e['a'],e['b']
        ok = a*b==n and len(A)==a and len(B)==b
        ok &= len({x.tobytes() for x in A})==a and len({x.tobytes() for x in B})==b
        ok &= all(sorted(x.tolist())==list(range(deg)) for x in A) and all(sorted(x.tolist())==list(range(deg)) for x in B)
        ok &= all(x.tobytes() in Gs for x in A) and all(y.tobytes() in Gs for y in B)
        # products x*y (GAP): (x*y)[i] = y[x[i]]  -> B[:, A] gives for each y, each x
        P = set()
        for x in A:
            prods = B[:, x]       # rows: y[x[i]]
            for row in prods: P.add(row.tobytes())
        ok &= len(P)==n
        # alternative (other convention) for information only
        print('  a=%d b=%d |A|=%d |B|=%d distinct_products=%d ok=%s'%(a,b,len(A),len(B),len(P),ok))
        allok &= ok
    print('  FILE OK:', allok); return allok
res = [check(f) for f in sys.argv[1:]]
print('ALL OK', all(res))
