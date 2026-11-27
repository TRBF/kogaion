import sys, time
import chainsat
from cert import check
# monkeypatch: add exclusion constraints via fixed targets trick
n = int(sys.argv[1]); W = int(sys.argv[2]); mode = sys.argv[3] if len(sys.argv) > 3 else 'both'
orig_add = None
targets = [list(range(-i, i + 1)) for i in range(1, n + 1)]
# implement exclusion by re-encoding: copy of chain() with extra clauses
import inspect
src = inspect.getsource(chainsat.chain)
src = src.replace("    for i, T in enumerate(targets, start=1):\n        for t in T: add([IN(t, i)])",
"""    for i, T in enumerate(targets, start=1):
        for t in T: add([IN(t, i)])
        if i < K:
            for x in EXCL(i): add([neg(IN(x, i))])""")
ns = dict(chainsat.__dict__)
if mode == 'both': ns['EXCL'] = lambda i: [i + 1, -(i + 1)]
elif mode == 'pos': ns['EXCL'] = lambda i: [i + 1]
else: ns['EXCL'] = lambda i: [-(i + 1)]
exec(src, ns)
t0 = time.time()
r = ns['chain'](targets, -W, W)
if r is None: print("UNSAT", n, W, mode, round(time.time() - t0, 1))
else:
    for p in r: print(len(p), p, check(p)[:2])
    print(round(time.time() - t0, 1))
