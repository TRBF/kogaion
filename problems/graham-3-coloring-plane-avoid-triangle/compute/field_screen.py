"""Screen biquadratic CM fields K = Q(sqrt-a, sqrt-b) for conjugation-invariant
primes P | p (p small).  A prime of K is fixed by complex conjugation c iff c lies
in its decomposition group:
  - p unramified in K: iff p is inert in both Q(sqrt-a) and Q(sqrt-b);
  - p ramified in exactly one of Q(sqrt-a), Q(sqrt-b): iff p is inert in the other;
  - p ramified in both Q(sqrt-a), Q(sqrt-b): always (c generates the inertia group)
Conj-invariant primes of norm <= 3 always give a 3-colouring of H_T(K) (residue
digit colouring); norm 4,5 give one whenever T's three squared sides have equal
P-valuation.  We report the smallest such p."""
import sys
from sympy import factorint, legendre_symbol, isprime, primerange
def kron(D, p):
    # Kronecker symbol (D/p) for prime p; returns 0 if ramified
    if p == 2:
        if D % 4 != 1 % 4 and D % 4 != 1: pass
        if D % 2 == 0: return 0
        if D % 4 != 1: return 0  # disc of Q(sqrt D) is 4D -> 2 ramified
        return 1 if D % 8 == 1 else -1
    if D % p == 0: return 0
    return legendre_symbol(D % p, p)
def sqf(n):
    s = 1
    for p, e in factorint(abs(n)).items():
        if e % 2: s *= p
    return s * (1 if n > 0 else -1)
def bad_primes(a, b, pmax=60):
    out = []
    for p in primerange(2, pmax):
        ka, kb, kc = kron(-a, p), kron(-b, p), kron(sqf(a * b), p)
        if ka == 0 and kb == 0:
            bad = True   # inertia group = Gal(K/Q(sqrt ab)) = {1, c}
        elif ka == 0:
            bad = (kb == -1)
        elif kb == 0:
            bad = (ka == -1)
        else:
            bad = (ka == -1 and kb == -1)
        if bad:
            out.append(p)
    return out
if __name__ == '__main__':
    res = []
    for a in range(1, 80):
        if sqf(a) != a: continue
        for b in range(a + 1, 120):
            if sqf(b) != b: continue
            bp = bad_primes(a, b)
            res.append((bp[0] if bp else 999, a, b, bp[:6]))
    res.sort(reverse=True)
    for r in res[:25]:
        print(r)
    print('Q(sqrt-3,sqrt-11):', bad_primes(3, 11))
