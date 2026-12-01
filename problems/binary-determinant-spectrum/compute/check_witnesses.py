"""Independent checker for explicit witnesses (does not import any other file of this
directory).  For every entry of the given JSON files ({"witnesses": {"v": {"B": [rows]}}}),
checks that B is an 11x11 matrix over {0,1} and that |det B| == v, computing det
with sympy's exact integer determinant (Berkowitz algorithm, a different code path
from the Bareiss/Fraction eliminations used elsewhere).

usage: python check_witnesses.py file1.json [file2.json ...]
prints the set of verified values.
"""
import sys, json
from sympy import Matrix

ok_vals = set()
bad = 0
for fn in sys.argv[1:]:
    W = json.load(open(fn))["witnesses"]
    for v, w in W.items():
        rows = w["B"]
        assert len(rows) == 11 and all(len(r) == 11 and set(r) <= {"0", "1"} for r in rows), v
        M = Matrix([[int(c) for c in r] for r in rows])
        d = M.det(method="berkowitz")
        if abs(int(d)) == int(v):
            ok_vals.add(int(v))
        else:
            bad += 1
            print("MISMATCH", fn, v, d)
vals = sorted(ok_vals)
# compress to intervals
iv = []
for x in vals:
    if iv and iv[-1][1] == x - 1:
        iv[-1][1] = x
    else:
        iv.append([x, x])
print("verified", len(vals), "values; mismatches:", bad)
print(" ".join(("%d" % a) if a == b else ("[%d,%d]" % (a, b)) for a, b in iv))
