import OpenProblems.HypercubeFactorization.Data16
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 16`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global16 : checkGlobal data16 = true := by decide +kernel

theorem chunk16_0 : checkRange data16 0 9 = true := by decide +kernel
theorem chunk16_1 : checkRange data16 9 2 = true := by decide +kernel
theorem chunk16_2 : checkRange data16 11 1 = true := by decide +kernel
theorem chunk16_3 : allR (checkPair data16 12) 0 12 = true := by decide +kernel
theorem chunk16_4 : allR (checkPair data16 13) 0 12 = true := by decide +kernel
theorem chunk16_5 : allR (checkPair data16 13) 12 1 = true := by decide +kernel
theorem chunk16_6 : allR (checkPair data16 14) 0 12 = true := by decide +kernel
theorem chunk16_7 : allR (checkPair data16 14) 12 2 = true := by decide +kernel
theorem chunk16_8 : allR (checkPair data16 15) 0 12 = true := by decide +kernel
theorem chunk16_9 : allR (checkPair data16 15) 12 3 = true := by decide +kernel

theorem all16 : checkRange data16 0 16 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data16) chunk16_0) chunk16_1) chunk16_2) (checkRange_one (D := data16) (s3 := 12) chunk16_3)) (checkRange_one (D := data16) (s3 := 13) (allR_append chunk16_4 chunk16_5))) (checkRange_one (D := data16) (s3 := 14) (allR_append chunk16_6 chunk16_7))) (checkRange_one (D := data16) (s3 := 15) (allR_append chunk16_8 chunk16_9)))

/-- `Q_16` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR16 : GoodR 16 3 := goodR_of_checkRange global16 all16

end HypercubeFactorization
