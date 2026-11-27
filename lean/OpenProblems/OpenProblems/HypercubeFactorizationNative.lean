import OpenProblems.HypercubeFactorization.LowerBound
import OpenProblems.HypercubeFactorization.NativeCerts

/-! **Uses `native_decide`** for the certificate checks (axiom `Lean.ofReduceBool`). -/

namespace HypercubeFactorization

/-- `r(d) = 3` for `3 ≤ d ≤ 54`; the certificate checks use `native_decide`. -/
theorem r_eq_three_native : ∀ d, 3 ≤ d → d ≤ 54 → r d = 3 := by
  intro d h1 h2
  interval_cases d
  · exact r_eq_three_of_goodR (by norm_num) goodR3_native
  · exact r_eq_three_of_goodR (by norm_num) goodR4_native
  · exact r_eq_three_of_goodR (by norm_num) goodR5_native
  · exact r_eq_three_of_goodR (by norm_num) goodR6_native
  · exact r_eq_three_of_goodR (by norm_num) goodR7_native
  · exact r_eq_three_of_goodR (by norm_num) goodR8_native
  · exact r_eq_three_of_goodR (by norm_num) goodR9_native
  · exact r_eq_three_of_goodR (by norm_num) goodR10_native
  · exact r_eq_three_of_goodR (by norm_num) goodR11_native
  · exact r_eq_three_of_goodR (by norm_num) goodR12_native
  · exact r_eq_three_of_goodR (by norm_num) goodR13_native
  · exact r_eq_three_of_goodR (by norm_num) goodR14_native
  · exact r_eq_three_of_goodR (by norm_num) goodR15_native
  · exact r_eq_three_of_goodR (by norm_num) goodR16_native
  · exact r_eq_three_of_goodR (by norm_num) goodR17_native
  · exact r_eq_three_of_goodR (by norm_num) goodR18_native
  · exact r_eq_three_of_goodR (by norm_num) goodR19_native
  · exact r_eq_three_of_goodR (by norm_num) goodR20_native
  · exact r_eq_three_of_goodR (by norm_num) goodR21_native
  · exact r_eq_three_of_goodR (by norm_num) goodR22_native
  · exact r_eq_three_of_goodR (by norm_num) goodR23_native
  · exact r_eq_three_of_goodR (by norm_num) goodR24_native
  · exact r_eq_three_of_goodR (by norm_num) goodR25_native
  · exact r_eq_three_of_goodR (by norm_num) goodR26_native
  · exact r_eq_three_of_goodR (by norm_num) goodR27_native
  · exact r_eq_three_of_goodR (by norm_num) goodR28_native
  · exact r_eq_three_of_goodR (by norm_num) goodR29_native
  · exact r_eq_three_of_goodR (by norm_num) goodR30_native
  · exact r_eq_three_of_goodR (by norm_num) goodR31_native
  · exact r_eq_three_of_goodR (by norm_num) goodR32_native
  · exact r_eq_three_of_goodR (by norm_num) goodR33_native
  · exact r_eq_three_of_goodR (by norm_num) goodR34_native
  · exact r_eq_three_of_goodR (by norm_num) goodR35_native
  · exact r_eq_three_of_goodR (by norm_num) goodR36_native
  · exact r_eq_three_of_goodR (by norm_num) goodR37_native
  · exact r_eq_three_of_goodR (by norm_num) goodR38_native
  · exact r_eq_three_of_goodR (by norm_num) goodR39_native
  · exact r_eq_three_of_goodR (by norm_num) goodR40_native
  · exact r_eq_three_of_goodR (by norm_num) goodR41_native
  · exact r_eq_three_of_goodR (by norm_num) goodR42_native
  · exact r_eq_three_of_goodR (by norm_num) goodR43_native
  · exact r_eq_three_of_goodR (by norm_num) goodR44_native
  · exact r_eq_three_of_goodR (by norm_num) goodR45_native
  · exact r_eq_three_of_goodR (by norm_num) goodR46_native
  · exact r_eq_three_of_goodR (by norm_num) goodR47_native
  · exact r_eq_three_of_goodR (by norm_num) goodR48_native
  · exact r_eq_three_of_goodR (by norm_num) goodR49_native
  · exact r_eq_three_of_goodR (by norm_num) goodR50_native
  · exact r_eq_three_of_goodR (by norm_num) goodR51_native
  · exact r_eq_three_of_goodR (by norm_num) goodR52_native
  · exact r_eq_three_of_goodR (by norm_num) goodR53_native
  · exact r_eq_three_of_goodR (by norm_num) goodR54_native

end HypercubeFactorization
