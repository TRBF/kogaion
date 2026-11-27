import OpenProblems.HypercubeFactorization.Data21
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 21`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global21 : checkGlobal data21 = true := by decide +kernel

theorem chunk21_0 : checkRange data21 0 9 = true := by decide +kernel
theorem chunk21_1 : checkRange data21 9 2 = true := by decide +kernel
theorem chunk21_2 : checkRange data21 11 1 = true := by decide +kernel
theorem chunk21_3 : allR (checkPair data21 12) 0 12 = true := by decide +kernel
theorem chunk21_4 : allR (checkPair data21 13) 0 12 = true := by decide +kernel
theorem chunk21_5 : allR (checkPair data21 13) 12 1 = true := by decide +kernel
theorem chunk21_6 : allR (checkPair data21 14) 0 12 = true := by decide +kernel
theorem chunk21_7 : allR (checkPair data21 14) 12 2 = true := by decide +kernel
theorem chunk21_8 : allR (checkPair data21 15) 0 12 = true := by decide +kernel
theorem chunk21_9 : allR (checkPair data21 15) 12 3 = true := by decide +kernel
theorem chunk21_10 : allR (checkPair data21 16) 0 12 = true := by decide +kernel
theorem chunk21_11 : allR (checkPair data21 16) 12 4 = true := by decide +kernel
theorem chunk21_12 : allR (checkPair data21 17) 0 12 = true := by decide +kernel
theorem chunk21_13 : allR (checkPair data21 17) 12 5 = true := by decide +kernel
theorem chunk21_14 : allR (checkPair data21 18) 0 12 = true := by decide +kernel
theorem chunk21_15 : allR (checkPair data21 18) 12 5 = true := by decide +kernel
theorem chunk21_16 : allR (checkPair data21 18) 17 1 = true := by decide +kernel
theorem chunk21_17 : allR (checkPair data21 19) 0 12 = true := by decide +kernel
theorem chunk21_18 : allR (checkPair data21 19) 12 5 = true := by decide +kernel
theorem chunk21_19 : allR (checkPair data21 19) 17 2 = true := by decide +kernel
theorem chunk21_20 : allR (checkPair data21 20) 0 12 = true := by decide +kernel
theorem chunk21_21 : allR (checkPair data21 20) 12 5 = true := by decide +kernel
theorem chunk21_22 : allR (checkPair data21 20) 17 3 = true := by decide +kernel

theorem all21 : checkRange data21 0 21 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data21) chunk21_0) chunk21_1) chunk21_2) (checkRange_one (D := data21) (s3 := 12) chunk21_3)) (checkRange_one (D := data21) (s3 := 13) (allR_append chunk21_4 chunk21_5))) (checkRange_one (D := data21) (s3 := 14) (allR_append chunk21_6 chunk21_7))) (checkRange_one (D := data21) (s3 := 15) (allR_append chunk21_8 chunk21_9))) (checkRange_one (D := data21) (s3 := 16) (allR_append chunk21_10 chunk21_11))) (checkRange_one (D := data21) (s3 := 17) (allR_append chunk21_12 chunk21_13))) (checkRange_one (D := data21) (s3 := 18) (allR_append (allR_append chunk21_14 chunk21_15) chunk21_16))) (checkRange_one (D := data21) (s3 := 19) (allR_append (allR_append chunk21_17 chunk21_18) chunk21_19))) (checkRange_one (D := data21) (s3 := 20) (allR_append (allR_append chunk21_20 chunk21_21) chunk21_22)))

/-- `Q_21` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR21 : GoodR 21 3 := goodR_of_checkRange global21 all21

end HypercubeFactorization
