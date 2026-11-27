import OpenProblems.HypercubeFactorization.Data19
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 19`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global19 : checkGlobal data19 = true := by decide +kernel

theorem chunk19_0 : checkRange data19 0 9 = true := by decide +kernel
theorem chunk19_1 : checkRange data19 9 2 = true := by decide +kernel
theorem chunk19_2 : checkRange data19 11 1 = true := by decide +kernel
theorem chunk19_3 : allR (checkPair data19 12) 0 12 = true := by decide +kernel
theorem chunk19_4 : allR (checkPair data19 13) 0 12 = true := by decide +kernel
theorem chunk19_5 : allR (checkPair data19 13) 12 1 = true := by decide +kernel
theorem chunk19_6 : allR (checkPair data19 14) 0 12 = true := by decide +kernel
theorem chunk19_7 : allR (checkPair data19 14) 12 2 = true := by decide +kernel
theorem chunk19_8 : allR (checkPair data19 15) 0 12 = true := by decide +kernel
theorem chunk19_9 : allR (checkPair data19 15) 12 3 = true := by decide +kernel
theorem chunk19_10 : allR (checkPair data19 16) 0 12 = true := by decide +kernel
theorem chunk19_11 : allR (checkPair data19 16) 12 4 = true := by decide +kernel
theorem chunk19_12 : allR (checkPair data19 17) 0 12 = true := by decide +kernel
theorem chunk19_13 : allR (checkPair data19 17) 12 5 = true := by decide +kernel
theorem chunk19_14 : allR (checkPair data19 18) 0 12 = true := by decide +kernel
theorem chunk19_15 : allR (checkPair data19 18) 12 5 = true := by decide +kernel
theorem chunk19_16 : allR (checkPair data19 18) 17 1 = true := by decide +kernel

theorem all19 : checkRange data19 0 19 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data19) chunk19_0) chunk19_1) chunk19_2) (checkRange_one (D := data19) (s3 := 12) chunk19_3)) (checkRange_one (D := data19) (s3 := 13) (allR_append chunk19_4 chunk19_5))) (checkRange_one (D := data19) (s3 := 14) (allR_append chunk19_6 chunk19_7))) (checkRange_one (D := data19) (s3 := 15) (allR_append chunk19_8 chunk19_9))) (checkRange_one (D := data19) (s3 := 16) (allR_append chunk19_10 chunk19_11))) (checkRange_one (D := data19) (s3 := 17) (allR_append chunk19_12 chunk19_13))) (checkRange_one (D := data19) (s3 := 18) (allR_append (allR_append chunk19_14 chunk19_15) chunk19_16)))

/-- `Q_19` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR19 : GoodR 19 3 := goodR_of_checkRange global19 all19

end HypercubeFactorization
