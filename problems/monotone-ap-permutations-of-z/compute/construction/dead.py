import sys, time, ast
from extsat import ext
from cert import check
P = ast.literal_eval(sys.argv[1]); t = int(sys.argv[2]); W = int(sys.argv[3])
t0 = time.time()
X = ext(P, [t], -W, W)
print(P, t, W, X, check(P + X)[:2] if X is not None else None, round(time.time() - t0, 1))
