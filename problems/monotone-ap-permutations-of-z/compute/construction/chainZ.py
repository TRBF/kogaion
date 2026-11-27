import sys, time
from extsat import ext
from cert import check
W = int(sys.argv[1]); Z = sys.argv[2] == 'Z'
lo = -W if Z else 0
targets = [0]
for i in range(1, W):
    targets += ([i, -i] if Z else [i])
P = []
for t in targets:
    if t in P: continue
    t0 = time.time(); X = None
    for K in range(1, 2 * W):
        X = ext(P, [t], lo, W, maxadd=K, Z=Z)
        if X is not None: break
    if X is None:
        print('STUCK at target', t, 'P=', P); break
    P = P + X
    print(t, X, check(P, Z=Z)[:2], round(time.time() - t0, 1), flush=True)
