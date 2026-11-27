import OpenProblems.HypercubeFactorization.LowerBound
import OpenProblems.HypercubeFactorization.CertK3
import OpenProblems.HypercubeFactorization.CertK4
import OpenProblems.HypercubeFactorization.CertK5
import OpenProblems.HypercubeFactorization.CertK6
import OpenProblems.HypercubeFactorization.CertK7
import OpenProblems.HypercubeFactorization.CertK8
import OpenProblems.HypercubeFactorization.CertK9
import OpenProblems.HypercubeFactorization.CertK10

/-!
# Behague's question: `r(d) = 3` for small `d`

`r d` (see `HypercubeFactorization.Statement`) is the least positive `r` such that some
1-factorization of the hypercube `Q_d` has every union of `r` distinct 1-factors connected.

* lower bound `r d ≥ 3` for all `d ≥ 3`: `not_goodR_one`, `not_goodR_two` (Laufer / Behague Thm 1);
* upper bound: explicit periodic 1-factorizations (lifts of base colourings of
  `Cay(𝔽₂^m, {a_i})`), certified via the Covering Lemma (`reach_all`) and a checker whose
  soundness is proved (`checkTriple_sound`, `glob_of_check`).
-/

namespace HypercubeFactorization

/-- **Main theorem (kernel-checked, no `native_decide`).** `r(d) = 3` for `3 ≤ d ≤ 10`. -/
theorem r_eq_three_kernel : ∀ d, 3 ≤ d → d ≤ 10 → r d = 3 := by
  intro d h1 h2
  interval_cases d
  · exact r_eq_three_of_goodR (by norm_num) goodR3
  · exact r_eq_three_of_goodR (by norm_num) goodR4
  · exact r_eq_three_of_goodR (by norm_num) goodR5
  · exact r_eq_three_of_goodR (by norm_num) goodR6
  · exact r_eq_three_of_goodR (by norm_num) goodR7
  · exact r_eq_three_of_goodR (by norm_num) goodR8
  · exact r_eq_three_of_goodR (by norm_num) goodR9
  · exact r_eq_three_of_goodR (by norm_num) goodR10

end HypercubeFactorization
