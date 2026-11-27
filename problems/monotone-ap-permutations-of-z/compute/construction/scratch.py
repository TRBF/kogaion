import sys, time
from extsat import ext
from cert import check
n = int(sys.argv[1]); W = int(sys.argv[2])
t0 = time.time()
X = ext([], list(range(-n, n + 1)), -W, W)
print(n, W, X, check(X)[:2] if X else None, round(time.time() - t0, 1))
