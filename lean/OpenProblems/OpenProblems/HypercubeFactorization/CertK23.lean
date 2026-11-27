import OpenProblems.HypercubeFactorization.Data23
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 23`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global23 : checkGlobal data23 = true := by decide +kernel

theorem chunk23_0 : checkRange data23 0 9 = true := by decide +kernel
theorem chunk23_1 : checkRange data23 9 2 = true := by decide +kernel
theorem chunk23_2 : checkRange data23 11 1 = true := by decide +kernel
theorem chunk23_3 : allR (checkPair data23 12) 0 12 = true := by decide +kernel
theorem chunk23_4 : allR (checkPair data23 13) 0 12 = true := by decide +kernel
theorem chunk23_5 : allR (checkPair data23 13) 12 1 = true := by decide +kernel
theorem chunk23_6 : allR (checkPair data23 14) 0 12 = true := by decide +kernel
theorem chunk23_7 : allR (checkPair data23 14) 12 2 = true := by decide +kernel
theorem chunk23_8 : allR (checkPair data23 15) 0 12 = true := by decide +kernel
theorem chunk23_9 : allR (checkPair data23 15) 12 3 = true := by decide +kernel
theorem chunk23_10 : allR (checkPair data23 16) 0 12 = true := by decide +kernel
theorem chunk23_11 : allR (checkPair data23 16) 12 4 = true := by decide +kernel
theorem chunk23_12 : allR (checkPair data23 17) 0 12 = true := by decide +kernel
theorem chunk23_13 : allR (checkPair data23 17) 12 5 = true := by decide +kernel
theorem chunk23_14 : allR (checkPair data23 18) 0 12 = true := by decide +kernel
theorem chunk23_15 : allR (checkPair data23 18) 12 5 = true := by decide +kernel
theorem chunk23_16 : allR (checkPair data23 18) 17 1 = true := by decide +kernel
theorem chunk23_17 : allR (checkPair data23 19) 0 12 = true := by decide +kernel
theorem chunk23_18 : allR (checkPair data23 19) 12 5 = true := by decide +kernel
theorem chunk23_19 : allR (checkPair data23 19) 17 2 = true := by decide +kernel
theorem chunk23_20 : allR (checkPair data23 20) 0 12 = true := by decide +kernel
theorem chunk23_21 : allR (checkPair data23 20) 12 5 = true := by decide +kernel
theorem chunk23_22 : allR (checkPair data23 20) 17 3 = true := by decide +kernel
theorem chunk23_23 : allR (checkPair data23 21) 0 12 = true := by decide +kernel
theorem chunk23_24 : allR (checkPair data23 21) 12 5 = true := by decide +kernel
theorem chunk23_25 : allR (checkPair data23 21) 17 4 = true := by decide +kernel
theorem chunk23_26 : allR (checkPair data23 22) 0 12 = true := by decide +kernel
theorem chunk23_27 : allR (checkPair data23 22) 12 5 = true := by decide +kernel
theorem chunk23_28 : allR (checkPair data23 22) 17 4 = true := by decide +kernel
theorem chunk23_29 : allR (checkPair data23 22) 21 1 = true := by decide +kernel

theorem all23 : checkRange data23 0 23 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data23) chunk23_0) chunk23_1) chunk23_2) (checkRange_one (D := data23) (s3 := 12) chunk23_3)) (checkRange_one (D := data23) (s3 := 13) (allR_append chunk23_4 chunk23_5))) (checkRange_one (D := data23) (s3 := 14) (allR_append chunk23_6 chunk23_7))) (checkRange_one (D := data23) (s3 := 15) (allR_append chunk23_8 chunk23_9))) (checkRange_one (D := data23) (s3 := 16) (allR_append chunk23_10 chunk23_11))) (checkRange_one (D := data23) (s3 := 17) (allR_append chunk23_12 chunk23_13))) (checkRange_one (D := data23) (s3 := 18) (allR_append (allR_append chunk23_14 chunk23_15) chunk23_16))) (checkRange_one (D := data23) (s3 := 19) (allR_append (allR_append chunk23_17 chunk23_18) chunk23_19))) (checkRange_one (D := data23) (s3 := 20) (allR_append (allR_append chunk23_20 chunk23_21) chunk23_22))) (checkRange_one (D := data23) (s3 := 21) (allR_append (allR_append chunk23_23 chunk23_24) chunk23_25))) (checkRange_one (D := data23) (s3 := 22) (allR_append (allR_append (allR_append chunk23_26 chunk23_27) chunk23_28) chunk23_29)))

/-- `Q_23` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR23 : GoodR 23 3 := goodR_of_checkRange global23 all23

end HypercubeFactorization
