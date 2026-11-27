"""Sanity check: if closure is over Z (allowing 2-torsion), n=4 must FAIL (A = Z_2^2)."""
import patterns
orig = patterns.in_span
def in_span_Z(basis, r):
    from fractions import Fraction
    n=len(r); res=[Fraction(a) for a in r]; xs=[]
    for b in basis:
        p=next(i for i in range(n) if b[i]!=0); c=res[p]/b[p]; xs.append(c)
        res=[ri-c*bi for ri,bi in zip(res,b)]
    return not any(res) and all(c.denominator==1 for c in xs)
patterns.in_span = in_span_Z
s = patterns.run(4)
print("failures with Z-closure:", s["fail"])
