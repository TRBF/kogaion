import OpenProblems.HypercubeFactorization.Data22
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 22`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global22 : checkGlobal data22 = true := by decide +kernel

theorem chunk22_0 : checkRange data22 0 9 = true := by decide +kernel
theorem chunk22_1 : checkRange data22 9 2 = true := by decide +kernel
theorem chunk22_2 : checkRange data22 11 1 = true := by decide +kernel
theorem chunk22_3 : allR (checkPair data22 12) 0 12 = true := by decide +kernel
theorem chunk22_4 : allR (checkPair data22 13) 0 12 = true := by decide +kernel
theorem chunk22_5 : allR (checkPair data22 13) 12 1 = true := by decide +kernel
theorem chunk22_6 : allR (checkPair data22 14) 0 12 = true := by decide +kernel
theorem chunk22_7 : allR (checkPair data22 14) 12 2 = true := by decide +kernel
theorem chunk22_8 : allR (checkPair data22 15) 0 12 = true := by decide +kernel
theorem chunk22_9 : allR (checkPair data22 15) 12 3 = true := by decide +kernel
theorem chunk22_10 : allR (checkPair data22 16) 0 12 = true := by decide +kernel
theorem chunk22_11 : allR (checkPair data22 16) 12 4 = true := by decide +kernel
theorem chunk22_12 : allR (checkPair data22 17) 0 12 = true := by decide +kernel
theorem chunk22_13 : allR (checkPair data22 17) 12 5 = true := by decide +kernel
theorem chunk22_14 : allR (checkPair data22 18) 0 12 = true := by decide +kernel
theorem chunk22_15 : allR (checkPair data22 18) 12 5 = true := by decide +kernel
theorem chunk22_16 : allR (checkPair data22 18) 17 1 = true := by decide +kernel
theorem chunk22_17 : allR (checkPair data22 19) 0 12 = true := by decide +kernel
theorem chunk22_18 : allR (checkPair data22 19) 12 5 = true := by decide +kernel
theorem chunk22_19 : allR (checkPair data22 19) 17 2 = true := by decide +kernel
theorem chunk22_20 : allR (checkPair data22 20) 0 12 = true := by decide +kernel
theorem chunk22_21 : allR (checkPair data22 20) 12 5 = true := by decide +kernel
theorem chunk22_22 : allR (checkPair data22 20) 17 3 = true := by decide +kernel
theorem chunk22_23 : allR (checkPair data22 21) 0 12 = true := by decide +kernel
theorem chunk22_24 : allR (checkPair data22 21) 12 5 = true := by decide +kernel
theorem chunk22_25 : allR (checkPair data22 21) 17 4 = true := by decide +kernel

theorem all22 : checkRange data22 0 22 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data22) chunk22_0) chunk22_1) chunk22_2) (checkRange_one (D := data22) (s3 := 12) chunk22_3)) (checkRange_one (D := data22) (s3 := 13) (allR_append chunk22_4 chunk22_5))) (checkRange_one (D := data22) (s3 := 14) (allR_append chunk22_6 chunk22_7))) (checkRange_one (D := data22) (s3 := 15) (allR_append chunk22_8 chunk22_9))) (checkRange_one (D := data22) (s3 := 16) (allR_append chunk22_10 chunk22_11))) (checkRange_one (D := data22) (s3 := 17) (allR_append chunk22_12 chunk22_13))) (checkRange_one (D := data22) (s3 := 18) (allR_append (allR_append chunk22_14 chunk22_15) chunk22_16))) (checkRange_one (D := data22) (s3 := 19) (allR_append (allR_append chunk22_17 chunk22_18) chunk22_19))) (checkRange_one (D := data22) (s3 := 20) (allR_append (allR_append chunk22_20 chunk22_21) chunk22_22))) (checkRange_one (D := data22) (s3 := 21) (allR_append (allR_append chunk22_23 chunk22_24) chunk22_25)))

/-- `Q_22` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR22 : GoodR 22 3 := goodR_of_checkRange global22 all22

end HypercubeFactorization
