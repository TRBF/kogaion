import OpenProblems.HypercubeFactorization.Data18
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 18`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global18 : checkGlobal data18 = true := by decide +kernel

theorem chunk18_0 : checkRange data18 0 9 = true := by decide +kernel
theorem chunk18_1 : checkRange data18 9 2 = true := by decide +kernel
theorem chunk18_2 : checkRange data18 11 1 = true := by decide +kernel
theorem chunk18_3 : allR (checkPair data18 12) 0 12 = true := by decide +kernel
theorem chunk18_4 : allR (checkPair data18 13) 0 12 = true := by decide +kernel
theorem chunk18_5 : allR (checkPair data18 13) 12 1 = true := by decide +kernel
theorem chunk18_6 : allR (checkPair data18 14) 0 12 = true := by decide +kernel
theorem chunk18_7 : allR (checkPair data18 14) 12 2 = true := by decide +kernel
theorem chunk18_8 : allR (checkPair data18 15) 0 12 = true := by decide +kernel
theorem chunk18_9 : allR (checkPair data18 15) 12 3 = true := by decide +kernel
theorem chunk18_10 : allR (checkPair data18 16) 0 12 = true := by decide +kernel
theorem chunk18_11 : allR (checkPair data18 16) 12 4 = true := by decide +kernel
theorem chunk18_12 : allR (checkPair data18 17) 0 12 = true := by decide +kernel
theorem chunk18_13 : allR (checkPair data18 17) 12 5 = true := by decide +kernel

theorem all18 : checkRange data18 0 18 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data18) chunk18_0) chunk18_1) chunk18_2) (checkRange_one (D := data18) (s3 := 12) chunk18_3)) (checkRange_one (D := data18) (s3 := 13) (allR_append chunk18_4 chunk18_5))) (checkRange_one (D := data18) (s3 := 14) (allR_append chunk18_6 chunk18_7))) (checkRange_one (D := data18) (s3 := 15) (allR_append chunk18_8 chunk18_9))) (checkRange_one (D := data18) (s3 := 16) (allR_append chunk18_10 chunk18_11))) (checkRange_one (D := data18) (s3 := 17) (allR_append chunk18_12 chunk18_13)))

/-- `Q_18` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR18 : GoodR 18 3 := goodR_of_checkRange global18 all18

end HypercubeFactorization
