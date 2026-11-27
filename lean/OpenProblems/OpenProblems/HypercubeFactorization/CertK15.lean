import OpenProblems.HypercubeFactorization.Data15
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 15`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global15 : checkGlobal data15 = true := by decide +kernel

theorem chunk15_0 : checkRange data15 0 9 = true := by decide +kernel
theorem chunk15_1 : checkRange data15 9 2 = true := by decide +kernel
theorem chunk15_2 : checkRange data15 11 1 = true := by decide +kernel
theorem chunk15_3 : allR (checkPair data15 12) 0 12 = true := by decide +kernel
theorem chunk15_4 : allR (checkPair data15 13) 0 12 = true := by decide +kernel
theorem chunk15_5 : allR (checkPair data15 13) 12 1 = true := by decide +kernel
theorem chunk15_6 : allR (checkPair data15 14) 0 12 = true := by decide +kernel
theorem chunk15_7 : allR (checkPair data15 14) 12 2 = true := by decide +kernel

theorem all15 : checkRange data15 0 15 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data15) chunk15_0) chunk15_1) chunk15_2) (checkRange_one (D := data15) (s3 := 12) chunk15_3)) (checkRange_one (D := data15) (s3 := 13) (allR_append chunk15_4 chunk15_5))) (checkRange_one (D := data15) (s3 := 14) (allR_append chunk15_6 chunk15_7)))

/-- `Q_15` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR15 : GoodR 15 3 := goodR_of_checkRange global15 all15

end HypercubeFactorization
