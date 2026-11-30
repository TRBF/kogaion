"""Independent enumeration (from CFSG order formulas) of nonabelian simple groups of order < BOUND.
Families with orders that can be < 1e5: A_n, L_n(q), U_n(q), S_2m(q)=PSp, O_n, G2(q), Sz(q), 2G2(q), 3D4, 2F4(2)', sporadics.
Exceptional/orthogonal ones are far above 1e5 except via isomorphisms already listed."""
from math import gcd, factorial, prod
BOUND = 100000
def ppowers(lim):
    out = []
    for q in range(2, lim):
        f = [p for p in range(2, q + 1) if q % p == 0 and all(p % r for r in range(2, p))]
        if len(f) == 1: out.append(q)
    return out
Q = ppowers(2000)
res = []
for n in range(5, 12):
    o = factorial(n) // 2
    if o < BOUND: res.append((o, 'A%d' % n))
for n in range(2, 8):
    for q in Q:
        o = q ** (n * (n - 1) // 2) * prod(q ** i - 1 for i in range(2, n + 1)) // gcd(n, q - 1)
        if o >= BOUND: break
        if (n, q) in [(2, 2), (2, 3)]: continue
        res.append((o, 'L%d(%d)' % (n, q)))
for n in range(3, 8):
    for q in Q:
        o = q ** (n * (n - 1) // 2) * prod(q ** i - (-1) ** i for i in range(2, n + 1)) // gcd(n, q + 1)
        if o >= BOUND: break
        if (n, q) == (3, 2): continue
        res.append((o, 'U%d(%d)' % (n, q)))
for m in range(2, 5):
    for q in Q:
        o = q ** (m * m) * prod(q ** (2 * i) - 1 for i in range(1, m + 1)) // gcd(2, q - 1)
        if o >= BOUND: break
        if (m, q) == (2, 2): continue
        res.append((o, 'S%d(%d)' % (2 * m, q)))
for q in Q:
    o = q ** 6 * (q ** 6 - 1) * (q ** 2 - 1)
    if o >= BOUND: break
    if q != 2: res.append((o, 'G2(%d)' % q))
for e in range(3, 12, 2):
    q = 2 ** e; o = q * q * (q * q + 1) * (q - 1)
    if o < BOUND: res.append((o, 'Sz(%d)' % q))
for e in range(3, 9, 2):
    q = 3 ** e; o = q ** 3 * (q ** 3 + 1) * (q - 1)
    if o < BOUND: res.append((o, '2G2(%d)' % q))
spor = {'M11': 7920, 'M12': 95040, 'J1': 175560, 'M22': 443520, 'J2': 604800}
for k, v in spor.items():
    if v < BOUND: res.append((v, k))
if 17971200 < BOUND: res.append((17971200, "2F4(2)'"))
res.sort()
for o, nm in res: print(o, nm)
