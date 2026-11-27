"""Heuristic statistics (floating point only in the reported frequencies):
  P_rand   : prob. a uniformly random cyclic ordering of a random k-set A is rainbow
  P_greedy : prob. one run of random greedy (random valid next element, no backtracking) closes a rainbow cycle
  sorted   : fraction of random A in Z_N whose natural sorted order (as integers 0..N-1) works
  aff_sorted: fraction of random A for which SOME affine image uA+g has a working sorted order
  ncol, maxcls: number of colours (restricted sumset size) and largest colour class (matching) in K_A
Usage: python3 heuristics.py N [trialsA]"""
import random, sys
from math import gcd
N = int(sys.argv[1]); TA = int(sys.argv[2]) if len(sys.argv) > 2 else 300
rng = random.Random(N)
units = [u for u in range(1, N) if gcd(u, N) == 1]
def rainbow(c):
    n = len(c); return len({(c[i] + c[(i + 1) % n]) % N for i in range(n)}) == n
def greedy(A):
    A = list(A); cur = rng.choice(A); first = cur; left = set(A) - {cur}; used = set(); 
    while left:
        opts = [x for x in left if (cur + x) % N not in used]
        if len(left) == 1:
            x = next(iter(left)); s1 = (cur + x) % N; s2 = (x + first) % N
            return s1 not in used and s2 not in used and s1 != s2
        if not opts: return False
        x = rng.choice(opts); used.add((cur + x) % N); left.remove(x); cur = x
    return False
print(f"# N={N}  k  P_rand  P_greedy  sorted  aff_sorted  mean_ncol  mean_maxcls  max_maxcls")
for k in sorted(set([3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, N - 3, N - 2, N - 1, N])):
    if k > N or k < 3: continue
    pr = pg = so = af = 0; ncol = mx = 0; mxx = 0
    R = 50
    for _ in range(TA):
        A = rng.sample(range(N), k)
        for _ in range(R):
            c = A[:]; rng.shuffle(c); pr += rainbow(c)
            pg += greedy(A)
        so += rainbow(sorted(A))
        ok = False
        for u in units:
            B = [(u * a) % N for a in A]
            for g in range(N):
                if rainbow(sorted((b + g) % N for b in B)): ok = True; break
            if ok: break
        af += ok
        cls = {}
        for i in range(k):
            for j in range(i + 1, k):
                s = (A[i] + A[j]) % N; cls[s] = cls.get(s, 0) + 1
        ncol += len(cls); m = max(cls.values()); mx += m; mxx = max(mxx, m)
    print(f"N={N} k={k} P_rand={pr/(TA*R):.4g} P_greedy={pg/(TA*R):.4g} sorted={so/TA:.3f} aff_sorted={af/TA:.3f} "
          f"ncol={ncol/TA:.1f} maxcls={mx/TA:.2f} max_maxcls={mxx}")
