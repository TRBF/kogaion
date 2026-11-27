"""Task 2 sanity: every finite set of integers has an ordering with no monotone 3-AP
(the 2-adic/binary order), hence none with a monotone 4-AP.  So the plain finite
window question "does [-m,m] (or [-a,b], or [1,m]) have a 4-AP-free ordering" is
SAT for every window; it carries no information about #195 by itself.
We verify the claim exhaustively for many windows with the O(N^2) checker."""
import sys, time
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ap4 import find_4aps, binary_order

t0 = time.time()
M = int(sys.argv[1]) if len(sys.argv) > 1 else 600
for m in list(range(1, 60)) + [100, 200, 400, M]:
    seq = binary_order(range(-m, m + 1))
    assert not find_4aps(seq, 3, limit=1), m
for a in range(0, 40):
    for b in range(0, 40):
        seq = binary_order(range(-a, b + 1))
        assert not find_4aps(seq, 3, limit=1), (a, b)
print(f"binary order is 3-AP-free on [-m,m] for m<60 and m in 100,200,400,{M}; "
      f"on all [-a,b], 0<=a,b<40.  {time.time()-t0:.1f}s")
print("example [-5,5]:", binary_order(range(-5, 6)))
