#!/usr/bin/env python3
"""Generate the top-level modules HypercubeFactorization.lean (kernel only) and
HypercubeFactorizationNative.lean (native_decide, flagged)."""
import sys
KMAX = int(sys.argv[1])
ROOT = '/data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems'
hdr = '''/-!
# Behague's question: `r(d) = 3` for small `d`

`r d` (see `HypercubeFactorization.Statement`) is the least positive `r` such that some
1-factorization of the hypercube `Q_d` has every union of `r` distinct 1-factors connected.

* lower bound `r d ≥ 3` for all `d ≥ 3`: `not_goodR_one`, `not_goodR_two` (Laufer / Behague Thm 1);
* upper bound: explicit periodic 1-factorizations (lifts of base colourings of
  `Cay(𝔽₂^m, {a_i})`), certified via the Covering Lemma (`reach_all`) and a checker whose
  soundness is proved (`checkTriple_sound`, `glob_of_check`).
-/
'''
L = [f"import OpenProblems.HypercubeFactorization.LowerBound"]
L += [f"import OpenProblems.HypercubeFactorization.CertK{d}" for d in range(3, KMAX + 1)]
L += ["", hdr, "namespace HypercubeFactorization", "",
      f"/-- **Main theorem (kernel-checked, no `native_decide`).** `r(d) = 3` for `3 ≤ d ≤ {KMAX}`. -/",
      f"theorem r_eq_three_kernel : ∀ d, 3 ≤ d → d ≤ {KMAX} → r d = 3 := by",
      "  intro d h1 h2", "  interval_cases d"]
L += [f"  · exact r_eq_three_of_goodR (by norm_num) goodR{d}" for d in range(3, KMAX + 1)]
L += ["", "end HypercubeFactorization", ""]
open(f"{ROOT}/HypercubeFactorization.lean", "w").write("\n".join(L))
N = ["import OpenProblems.HypercubeFactorization.LowerBound",
     "import OpenProblems.HypercubeFactorization.NativeCerts", "",
     "/-! **Uses `native_decide`** for the certificate checks (axiom `Lean.ofReduceBool`). -/", "",
     "namespace HypercubeFactorization", "",
     "/-- `r(d) = 3` for `3 ≤ d ≤ 54`; the certificate checks use `native_decide`. -/",
     "theorem r_eq_three_native : ∀ d, 3 ≤ d → d ≤ 54 → r d = 3 := by",
     "  intro d h1 h2", "  interval_cases d"]
N += [f"  · exact r_eq_three_of_goodR (by norm_num) goodR{d}_native" for d in range(3, 55)]
N += ["", "end HypercubeFactorization", ""]
open(f"{ROOT}/HypercubeFactorizationNative.lean", "w").write("\n".join(N))
