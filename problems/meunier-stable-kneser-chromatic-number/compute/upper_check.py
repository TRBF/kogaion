"""Independent check of the upper bound chi <= n-sk+s for given instances: brute-force vertex set (cyclic distance),
colour f(K) = min(min K + 1, n-sk+s) (1-based elements 1..n here), check properness. usage: upper_check.py s,k,n ..."""
import sys, itertools
for arg in sys.argv[1:]:
    s, k, n = map(int, arg.split(","))
    t = n - s*k + s
    V = [K for K in itertools.combinations(range(1, n+1), k)
         if all(s <= abs(a-b) <= n-s for a, b in itertools.combinations(K, 2))]
    col = {K: min(min(K), t) for K in V}
    bad = sum(1 for A, B in itertools.combinations(V, 2) if not set(A) & set(B) and col[A] == col[B])
    top = [K for K in V if min(K) >= t]
    print(f"(s,k,n)=({s},{k},{n}) |V|={len(V)} colours used={len(set(col.values()))} (= n-sk+s = {t}) conflicts={bad} sets with min>=t: {top}")
