import OpenProblems.HypercubeFactorization.Data17
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 17`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global17 : checkGlobal data17 = true := by decide +kernel

theorem chunk17_0 : checkRange data17 0 9 = true := by decide +kernel
theorem chunk17_1 : checkRange data17 9 2 = true := by decide +kernel
theorem chunk17_2 : checkRange data17 11 1 = true := by decide +kernel
theorem chunk17_3 : allR (checkPair data17 12) 0 12 = true := by decide +kernel
theorem chunk17_4 : allR (checkPair data17 13) 0 12 = true := by decide +kernel
theorem chunk17_5 : allR (checkPair data17 13) 12 1 = true := by decide +kernel
theorem chunk17_6 : allR (checkPair data17 14) 0 12 = true := by decide +kernel
theorem chunk17_7 : allR (checkPair data17 14) 12 2 = true := by decide +kernel
theorem chunk17_8 : allR (checkPair data17 15) 0 12 = true := by decide +kernel
theorem chunk17_9 : allR (checkPair data17 15) 12 3 = true := by decide +kernel
theorem chunk17_10 : allR (checkPair data17 16) 0 12 = true := by decide +kernel
theorem chunk17_11 : allR (checkPair data17 16) 12 4 = true := by decide +kernel

theorem all17 : checkRange data17 0 17 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data17) chunk17_0) chunk17_1) chunk17_2) (checkRange_one (D := data17) (s3 := 12) chunk17_3)) (checkRange_one (D := data17) (s3 := 13) (allR_append chunk17_4 chunk17_5))) (checkRange_one (D := data17) (s3 := 14) (allR_append chunk17_6 chunk17_7))) (checkRange_one (D := data17) (s3 := 15) (allR_append chunk17_8 chunk17_9))) (checkRange_one (D := data17) (s3 := 16) (allR_append chunk17_10 chunk17_11)))

/-- `Q_17` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR17 : GoodR 17 3 := goodR_of_checkRange global17 all17

end HypercubeFactorization
