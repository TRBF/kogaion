import OpenProblems.HypercubeFactorization.Data14
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 14`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global14 : checkGlobal data14 = true := by decide +kernel

theorem chunk14_0 : checkRange data14 0 9 = true := by decide +kernel
theorem chunk14_1 : checkRange data14 9 2 = true := by decide +kernel
theorem chunk14_2 : checkRange data14 11 1 = true := by decide +kernel
theorem chunk14_3 : allR (checkPair data14 12) 0 12 = true := by decide +kernel
theorem chunk14_4 : allR (checkPair data14 13) 0 12 = true := by decide +kernel
theorem chunk14_5 : allR (checkPair data14 13) 12 1 = true := by decide +kernel

theorem all14 : checkRange data14 0 14 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data14) chunk14_0) chunk14_1) chunk14_2) (checkRange_one (D := data14) (s3 := 12) chunk14_3)) (checkRange_one (D := data14) (s3 := 13) (allR_append chunk14_4 chunk14_5)))

/-- `Q_14` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR14 : GoodR 14 3 := goodR_of_checkRange global14 all14

end HypercubeFactorization
