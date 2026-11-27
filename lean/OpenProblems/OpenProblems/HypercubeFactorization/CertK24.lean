import OpenProblems.HypercubeFactorization.Data24
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 24`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global24 : checkGlobal data24 = true := by decide +kernel

theorem chunk24_0 : checkRange data24 0 9 = true := by decide +kernel
theorem chunk24_1 : checkRange data24 9 2 = true := by decide +kernel
theorem chunk24_2 : checkRange data24 11 1 = true := by decide +kernel
theorem chunk24_3 : allR (checkPair data24 12) 0 12 = true := by decide +kernel
theorem chunk24_4 : allR (checkPair data24 13) 0 12 = true := by decide +kernel
theorem chunk24_5 : allR (checkPair data24 13) 12 1 = true := by decide +kernel
theorem chunk24_6 : allR (checkPair data24 14) 0 12 = true := by decide +kernel
theorem chunk24_7 : allR (checkPair data24 14) 12 2 = true := by decide +kernel
theorem chunk24_8 : allR (checkPair data24 15) 0 12 = true := by decide +kernel
theorem chunk24_9 : allR (checkPair data24 15) 12 3 = true := by decide +kernel
theorem chunk24_10 : allR (checkPair data24 16) 0 12 = true := by decide +kernel
theorem chunk24_11 : allR (checkPair data24 16) 12 4 = true := by decide +kernel
theorem chunk24_12 : allR (checkPair data24 17) 0 12 = true := by decide +kernel
theorem chunk24_13 : allR (checkPair data24 17) 12 5 = true := by decide +kernel
theorem chunk24_14 : allR (checkPair data24 18) 0 12 = true := by decide +kernel
theorem chunk24_15 : allR (checkPair data24 18) 12 5 = true := by decide +kernel
theorem chunk24_16 : allR (checkPair data24 18) 17 1 = true := by decide +kernel
theorem chunk24_17 : allR (checkPair data24 19) 0 12 = true := by decide +kernel
theorem chunk24_18 : allR (checkPair data24 19) 12 5 = true := by decide +kernel
theorem chunk24_19 : allR (checkPair data24 19) 17 2 = true := by decide +kernel
theorem chunk24_20 : allR (checkPair data24 20) 0 12 = true := by decide +kernel
theorem chunk24_21 : allR (checkPair data24 20) 12 5 = true := by decide +kernel
theorem chunk24_22 : allR (checkPair data24 20) 17 3 = true := by decide +kernel
theorem chunk24_23 : allR (checkPair data24 21) 0 12 = true := by decide +kernel
theorem chunk24_24 : allR (checkPair data24 21) 12 5 = true := by decide +kernel
theorem chunk24_25 : allR (checkPair data24 21) 17 4 = true := by decide +kernel
theorem chunk24_26 : allR (checkPair data24 22) 0 12 = true := by decide +kernel
theorem chunk24_27 : allR (checkPair data24 22) 12 5 = true := by decide +kernel
theorem chunk24_28 : allR (checkPair data24 22) 17 4 = true := by decide +kernel
theorem chunk24_29 : allR (checkPair data24 22) 21 1 = true := by decide +kernel
theorem chunk24_30 : allR (checkPair data24 23) 0 12 = true := by decide +kernel
theorem chunk24_31 : allR (checkPair data24 23) 12 5 = true := by decide +kernel
theorem chunk24_32 : allR (checkPair data24 23) 17 4 = true := by decide +kernel
theorem chunk24_33 : allR (checkPair data24 23) 21 2 = true := by decide +kernel

theorem all24 : checkRange data24 0 24 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data24) chunk24_0) chunk24_1) chunk24_2) (checkRange_one (D := data24) (s3 := 12) chunk24_3)) (checkRange_one (D := data24) (s3 := 13) (allR_append chunk24_4 chunk24_5))) (checkRange_one (D := data24) (s3 := 14) (allR_append chunk24_6 chunk24_7))) (checkRange_one (D := data24) (s3 := 15) (allR_append chunk24_8 chunk24_9))) (checkRange_one (D := data24) (s3 := 16) (allR_append chunk24_10 chunk24_11))) (checkRange_one (D := data24) (s3 := 17) (allR_append chunk24_12 chunk24_13))) (checkRange_one (D := data24) (s3 := 18) (allR_append (allR_append chunk24_14 chunk24_15) chunk24_16))) (checkRange_one (D := data24) (s3 := 19) (allR_append (allR_append chunk24_17 chunk24_18) chunk24_19))) (checkRange_one (D := data24) (s3 := 20) (allR_append (allR_append chunk24_20 chunk24_21) chunk24_22))) (checkRange_one (D := data24) (s3 := 21) (allR_append (allR_append chunk24_23 chunk24_24) chunk24_25))) (checkRange_one (D := data24) (s3 := 22) (allR_append (allR_append (allR_append chunk24_26 chunk24_27) chunk24_28) chunk24_29))) (checkRange_one (D := data24) (s3 := 23) (allR_append (allR_append (allR_append chunk24_30 chunk24_31) chunk24_32) chunk24_33)))

/-- `Q_24` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR24 : GoodR 24 3 := goodR_of_checkRange global24 all24

end HypercubeFactorization
