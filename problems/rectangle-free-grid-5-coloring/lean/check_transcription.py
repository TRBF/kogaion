#!/usr/bin/env python3
"""Re-parse grid data from RectangleFree.lean (both copies) and compare with the text files.
Also independently re-check rectangle-freeness in Python."""
import os, re, hashlib, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(HERE, "..", "compute", "solutions")
LEANS = [os.path.join(HERE, "RectangleFree.lean"),
         "/data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems/RectangleFree.lean"]
ok = True
for lp in LEANS:
    src = open(lp).read()
    defs = re.findall(r"def grid_(\d+)x(\d+) : Fin (\d+) → Fin (\d+) → Fin 5 := !\[\n(.*?)\]\n", src, re.S)
    assert len(defs) == 4, lp
    for n, m, n2, m2, body in defs:
        assert (n, m) == (n2, m2)
        rows = ["".join(re.findall(r"\d", r)) for r in re.findall(r"!\[([^\]]*)\]", body)]
        txt = "\n".join(rows) + "\n"
        ref = open(os.path.join(SOL, f"grid_{n}x{m}.txt")).read()
        ref = "\n".join(l.strip() for l in ref.splitlines() if l.strip()) + "\n"
        same = txt == ref and len(rows) == int(n) and all(len(r) == int(m) for r in rows)
        rf = all(not (rows[a][j] == rows[a][k] == rows[b][j] == rows[b][k])
                 for a, b in itertools.combinations(range(len(rows)), 2)
                 for j, k in itertools.combinations(range(len(rows[0])), 2))
        print(f"{os.path.basename(os.path.dirname(lp))}/RectangleFree.lean grid_{n}x{m}: "
              f"sha256(lean)={hashlib.sha256(txt.encode()).hexdigest()[:16]} "
              f"sha256(txt)={hashlib.sha256(ref.encode()).hexdigest()[:16]} match={same} python_rect_free={rf}")
        ok &= same and rf
print("ALL OK" if ok else "MISMATCH")
