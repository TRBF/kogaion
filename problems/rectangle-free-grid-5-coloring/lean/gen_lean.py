#!/usr/bin/env python3
"""Generate RectangleFree.lean from compute/solutions/grid_*.txt."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(HERE, "..", "compute", "solutions")
GRIDS = ["11x36", "11x37", "11x38", "12x36"]

def load(name):
    rows = [l.strip() for l in open(os.path.join(SOL, f"grid_{name}.txt")) if l.strip()]
    n, m = map(int, name.split("x"))
    assert len(rows) == n and all(len(r) == m and set(r) <= set("01234") for r in rows), name
    return rows

def grid_def(name, rows):
    n, m = map(int, name.split("x"))
    body = ",\n".join("  ![" + ", ".join(r) + "]" for r in rows)
    return (f"/-- The {n} x {m} grid from `compute/solutions/grid_{name}.txt`\n"
            f"(row `i` = line `i+1` of the file, column `j` = character `j+1`). -/\n"
            f"def grid_{name} : Fin {n} → Fin {m} → Fin 5 := ![\n{body}]\n")

def thm(name):
    n, m = map(int, name.split("x"))
    return f"""
theorem grid_{name}_rectangleFree : RectangleFree grid_{name} := by
  exact rectangleFree_of_check _ (by decide +kernel)

theorem exists_rectangleFree_{name} : ∃ c : Fin {n} → Fin {m} → Fin 5, RectangleFree c :=
  ⟨grid_{name}, grid_{name}_rectangleFree⟩
"""

if __name__ == "__main__":
    header = open(os.path.join(HERE, "header.lean.in")).read()
    out = [header]
    for g in GRIDS:
        out.append(grid_def(g, load(g)))
        out.append(thm(g))
    out.append("end RectangleFreeGrid5\n\n#print axioms RectangleFreeGrid5.rectangleFree_iff_ne")
    for t in ["rectangleFree_of_check"] + [f"grid_{g}_rectangleFree" for g in GRIDS] + [f"exists_rectangleFree_{g}" for g in GRIDS]:
        out.append(f"#print axioms RectangleFreeGrid5.{t}")
    sys.stdout.write("\n".join(out) + "\n")
